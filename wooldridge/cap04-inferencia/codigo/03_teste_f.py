"""Capítulo 4 do Wooldridge, seções 4.5 e 4.6: o teste F e como apresentar resultados.

Cada lição imprime um resultado e, logo abaixo (linhas que começam com "->"),
o que ele quer dizer. Leia junto com a parte 5 do GUIA.md.

Uso: python codigo/03_teste_f.py
"""
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.formula.api as smf
from scipy import stats

from comum import RESULTADOS, br, carregar, leia, p_br, titulo

# ---------------------------------------------------------------------------
titulo("Lição 4.10. Três variáveis 'insignificantes' que juntas importam (seção 4.5, base MLB1)")
b = carregar("mlb1")
irrestrito = smf.ols("np.log(salary) ~ years + gamesyr + bavg + hrunsyr + rbisyr", data=b).fit()
restrito = smf.ols("np.log(salary) ~ years + gamesyr", data=b).fit()
print(f"Modelo irrestrito (n = {int(irrestrito.nobs)}):")
for v in ["years", "gamesyr", "bavg", "hrunsyr", "rbisyr"]:
    print(f"  {v:>8}: coef {br(irrestrito.params[v], 5)}   EP {br(irrestrito.bse[v], 5)}   t = {br(irrestrito.tvalues[v], 2)}")
leia("salary = salário anual do jogador de beisebol; years = anos na liga; gamesyr = jogos por ano;")
leia("bavg = média de rebatidas; hrunsyr = home runs por ano; rbisyr = corridas impulsionadas por ano.")
leia("As três últimas medem o DESEMPENHO do jogador. Nenhuma tem |t| > 1,97: uma a uma, nenhuma é significante.")
leia("Conclusão apressada (e errada): 'o desempenho não afeta o salário'.")

q = 3
gl = int(irrestrito.df_resid)
sqr_r, sqr_ir = restrito.ssr, irrestrito.ssr
F = ((sqr_r - sqr_ir) / q) / (sqr_ir / gl)
print(f"\nSQR restrito (sem as 3)  = {br(sqr_r, 3)}   R² = {br(restrito.rsquared, 4)}")
print(f"SQR irrestrito (com as 3) = {br(sqr_ir, 3)}   R² = {br(irrestrito.rsquared, 4)}")
print(f"F = [(SQR_r - SQR_ir) / q] / [SQR_ir / (n - k - 1)] = [({br(sqr_r, 2)} - {br(sqr_ir, 2)}) / {q}] / [{br(sqr_ir, 2)} / {gl}] = {br(F, 2)}")
F_r2 = ((irrestrito.rsquared - restrito.rsquared) / q) / ((1 - irrestrito.rsquared) / gl)
print(f"Forma R²: F = [(R²_ir - R²_r) / q] / [(1 - R²_ir) / (n - k - 1)] = {br(F_r2, 2)}")
c5, c1 = stats.f.ppf(0.95, q, gl), stats.f.ppf(0.99, q, gl)
pF = 1 - stats.f.cdf(F, q, gl)
print(f"Valores críticos F({q}, {gl}): 5% -> {br(c5, 2)}   1% -> {br(c1, 2)}   p-valor = {p_br(pF)}")
teste = irrestrito.f_test("bavg = 0, hrunsyr = 0, rbisyr = 0")
print(f"Conferência com statsmodels (f_test): F = {br(float(teste.fvalue), 2)}")
leia("H0: beta_bavg = beta_hrunsyr = beta_rbisyr = 0 (as três juntas não importam).")
leia("Ideia do F: tirar as 3 variáveis piora quanto o ajuste? SQR é o erro total que sobra. Sem elas, o erro")
leia(f"sobe de {br(sqr_ir, 1)} para {br(sqr_r, 1)}. O F mede se esse aumento é grande demais para ser acaso.")
leia(f"F = {br(F, 2)}, muito acima de {br(c1, 2)}: rejeitamos H0 até a 1%. O desempenho importa, sim.")
leia("Por que os t's enganaram? hrunsyr e rbisyr andam muito juntas (quem faz home run também impulsiona")
leia("corridas): multicolinearidade. O modelo sabe que o conjunto importa, mas não consegue dividir o crédito.")
corr = b[["hrunsyr", "rbisyr"]].corr().iloc[0, 1]
leia(f"Correlação entre hrunsyr e rbisyr: {br(corr, 3)}.")
leia("q = número de restrições (3 coeficientes iguais a zero); n - k - 1 = gl do modelo irrestrito.")

fig, ax = plt.subplots(figsize=(8, 4.5))
grade = np.linspace(0, 12, 500)
ax.plot(grade, stats.f.pdf(grade, q, gl), color="#1f3b5c", lw=2, label=f"distribuição F({q}, {gl}), se H0 for verdadeira")
cauda = grade[grade > c5]
ax.fill_between(cauda, stats.f.pdf(cauda, q, gl), color="#c0392b", alpha=0.6, label=f"5% mais extremos (F > {br(c5, 2)})")
ax.axvline(F, color="#e67e22", lw=2.5, label=f"F calculado = {br(F, 2)}")
ax.set_xlabel("estatística F")
ax.set_ylabel("densidade")
ax.set_title("Salários de beisebol: o F das 3 medidas de desempenho cai muito longe na cauda")
ax.legend(fontsize=9)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig3_teste_f_mlb1.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
titulo("Lição 4.11. Os dois modelos precisam usar as mesmas observações (Exemplo 4.9, base BWGHT)")
w = carregar("bwght")
amostra = w.dropna(subset=["motheduc", "fatheduc"])
ir = smf.ols("bwght ~ cigs + parity + faminc + motheduc + fatheduc", data=w).fit()
r_errado = smf.ols("bwght ~ cigs + parity + faminc", data=w).fit()
r_certo = smf.ols("bwght ~ cigs + parity + faminc", data=amostra).fit()
print(f"Base completa: {len(w)} bebês. Com educação do pai e da mãe preenchidas: {len(amostra)}")
print(f"Irrestrito (com motheduc, fatheduc): n = {int(ir.nobs)}, R² = {br(ir.rsquared, 4)}")
print(f"Restrito na base toda:              n = {int(r_errado.nobs)}, R² = {br(r_errado.rsquared, 4)}  <- ERRADO comparar")
print(f"Restrito na mesma amostra:          n = {int(r_certo.nobs)}, R² = {br(r_certo.rsquared, 4)}")
q2, gl2 = 2, int(ir.df_resid)
F2 = ((ir.rsquared - r_certo.rsquared) / q2) / ((1 - ir.rsquared) / gl2)
print(f"F = {br(F2, 3)}   crítico 5% F({q2}, {gl2}) = {br(stats.f.ppf(0.95, q2, gl2), 2)}   p-valor = {br(1 - stats.f.cdf(F2, q2, gl2), 3)}")
leia("bwght = peso ao nascer (onças); cigs = cigarros por dia na gravidez; parity = ordem de nascimento;")
leia("faminc = renda familiar (mil US$); motheduc e fatheduc = anos de estudo da mãe e do pai.")
leia("H0: a educação dos pais não afeta o peso, dadas as outras variáveis (beta_motheduc = beta_fatheduc = 0).")
leia(f"Faltam dados de educação para {len(w) - len(amostra)} bebês. Se estimarmos o modelo restrito na base toda, os dois")
leia("R² vêm de amostras diferentes e a conta do F não vale. O restrito tem de ser estimado nas mesmas 1.191 linhas.")
leia(f"F = {br(F2, 2)} com p = {br(1 - stats.f.cdf(F2, q2, gl2), 2)}: não rejeitamos H0. A educação dos pais, em conjunto, não tem")
leia("efeito distinguível de zero sobre o peso ao nascer depois de controlar cigarros, ordem e renda.")

# ---------------------------------------------------------------------------
titulo("Lição 4.12. O F de significância geral da regressão")
print(f"MLB1, modelo com 5 variáveis: F = {br(irrestrito.fvalue, 2)}   p-valor = {p_br(irrestrito.f_pvalue)}")
print(f"BWGHT, modelo com 5 variáveis: F = {br(ir.fvalue, 2)}   p-valor = {p_br(ir.f_pvalue)}   R² = {br(ir.rsquared, 4)}")
leia("Todo programa de regressão imprime um F 'da regressão'. Ele testa H0: TODOS os coeficientes (menos o")
leia("intercepto) são zero, isto é, nenhuma variável ajuda a explicar y. O restrito é um modelo só com intercepto.")
leia(f"No BWGHT, o R² é só {br(ir.rsquared, 3)}, mas o F rejeita H0 com folga: as variáveis, juntas, explicam pouco,")
leia("mas explicam alguma coisa. R² baixo e F significante convivem bem.")

# ---------------------------------------------------------------------------
titulo("Lição 4.13. O teste t é um caso particular do F")
f_um = irrestrito.f_test("bavg = 0")
print(f"MLB1: t de bavg = {br(irrestrito.tvalues['bavg'], 4)}   t² = {br(irrestrito.tvalues['bavg'] ** 2, 4)}"
      f"   F de 'bavg = 0' = {br(float(f_um.fvalue), 4)}")
leia("Com uma só restrição, F = t² e os p-valores bilaterais são idênticos. Para uma hipótese sobre UM")
leia("coeficiente, use o t (ele ainda permite o teste unilateral). O F é para várias restrições ao mesmo tempo.")

# ---------------------------------------------------------------------------
titulo("Lição 4.14. Restrições lineares gerais: o avaliador de imóveis acerta? (seção 4.5, base HPRICE1)")
h = carregar("hprice1")
m = smf.ols("np.log(price) ~ np.log(assess) + np.log(lotsize) + np.log(sqrft) + bdrms", data=h).fit()
for v in ["np.log(assess)", "np.log(lotsize)", "np.log(sqrft)", "bdrms"]:
    print(f"  {v:>16}: coef {br(m.params[v], 4)}   EP {br(m.bse[v], 4)}")
# Modelo restrito: log(price) - log(assess) = beta0 + u
h["dif"] = np.log(h.price) - np.log(h.assess)
rr = smf.ols("dif ~ 1", data=h).fit()
q4, gl4 = 4, int(m.df_resid)
F4 = ((rr.ssr - m.ssr) / q4) / (m.ssr / gl4)
f_sm = m.f_test("np.log(assess) = 1, np.log(lotsize) = 0, np.log(sqrft) = 0, bdrms = 0")
print(f"SQR restrito = {br(rr.ssr, 3)}   SQR irrestrito = {br(m.ssr, 3)}   n = {int(m.nobs)}")
print(f"F = {br(F4, 3)}  (statsmodels: {br(float(f_sm.fvalue), 3)})   crítico 5% F({q4}, {gl4}) = {br(stats.f.ppf(0.95, q4, gl4), 2)}"
      f"   p-valor = {br(1 - stats.f.cdf(F4, q4, gl4), 3)}")
leia("price = preço de venda; assess = valor avaliado pela prefeitura antes da venda (para cobrar imposto).")
leia("Se a avaliação é 'racional', um preço 1% maior na avaliação vem com preço de venda 1% maior")
leia("(beta_assess = 1) e, dada a avaliação, terreno, área e quartos não acrescentam nada (os outros = 0).")
leia("São 4 restrições. O modelo restrito vira log(price) - log(assess) = beta0 + u. Aqui só a forma SQR")
leia("serve: os y dos dois modelos são diferentes, então os R² não são comparáveis.")
leia(f"F = {br(F4, 2)}, bem abaixo do crítico: não rejeitamos H0. Os dados são compatíveis com avaliações racionais.")

# ---------------------------------------------------------------------------
titulo("Lição 4.15. Como apresentar os resultados (Exemplo 4.10, base MEAP93)")
e = carregar("meap93")
e["b_s"] = e.benefits / e.salary
modelos = [
    smf.ols("np.log(salary) ~ b_s", data=e).fit(),
    smf.ols("np.log(salary) ~ b_s + np.log(enroll) + np.log(staff)", data=e).fit(),
    smf.ols("np.log(salary) ~ b_s + np.log(enroll) + np.log(staff) + droprate + gradrate", data=e).fit(),
]
nomes = [("b_s", "benefícios/salário"), ("np.log(enroll)", "log(enroll)"), ("np.log(staff)", "log(staff)"),
         ("droprate", "droprate"), ("gradrate", "gradrate"), ("Intercept", "intercepto")]
print(f"{'Variável dependente: log(salary)':<34}{'(1)':>12}{'(2)':>12}{'(3)':>12}")
for v, rot in nomes:
    linha_c = f"{rot:<34}"
    linha_e = f"{'':<34}"
    for mm in modelos:
        if v in mm.params:
            linha_c += f"{br(mm.params[v], 4):>12}"
            linha_e += f"{'(' + br(mm.bse[v], 4) + ')':>12}"
        else:
            linha_c += f"{'—':>12}"
            linha_e += f"{'':>12}"
    print(linha_c)
    print(linha_e)
print(f"{'Observações':<34}" + "".join(f"{int(mm.nobs):>12}" for mm in modelos))
print(f"{'R²':<34}" + "".join(f"{br(mm.rsquared, 3):>12}" for mm in modelos))
b3 = modelos[2].params["b_s"]
leia("Formato padrão de artigo: cada coluna é um modelo, o erro-padrão fica entre parênteses embaixo do")
leia("coeficiente, e no pé da tabela vão n e R². Com isso o leitor calcula t e IC sozinho.")
leia("salary = salário anual médio dos professores; benefits = benefícios (saúde, previdência) por professor.")
leia("Teoria: quem ganha mais benefícios aceita salário menor. Se a troca é de 1 por 1, beta_b_s = -1.")
t1 = (modelos[0].params["b_s"] + 1) / modelos[0].bse["b_s"]
t3 = (b3 + 1) / modelos[2].bse["b_s"]
leia(f"Coluna (1), sem controles: {br(modelos[0].params['b_s'], 3)}, EP {br(modelos[0].bse['b_s'], 3)}. Para H0: beta = -1,")
leia(f"t = ({br(modelos[0].params['b_s'], 3)} + 1) / {br(modelos[0].bse['b_s'], 3)} = {br(t1, 2)}: não rejeitamos a troca de 1 por 1.")
leia(f"Coluna (3): com tamanho da escola e qualidade (evasão, conclusão) constantes, {br(b3, 3)}: benefícios 10 pontos")
leia(f"percentuais maiores (em relação ao salário) -> salário ~{br(-10 * b3, 1)}% menor. Para H0: beta = -1, t = {br(t3, 2)} > 1,97:")
leia("agora rejeitamos. Com os controles, a troca existe (o coeficiente é negativo e significante) mas é menor")
leia("que 1 por 1. A conclusão mudou ao adicionar controles: por isso se mostram várias colunas.")
