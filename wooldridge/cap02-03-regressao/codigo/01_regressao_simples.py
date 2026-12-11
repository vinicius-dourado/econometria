"""Capítulo 2 do Wooldridge: o modelo de regressão simples.

Cada lição imprime um resultado e, logo abaixo (linhas que começam com "->"),
o que ele quer dizer. Leia junto com a parte 2 do GUIA.md.

Uso: python codigo/01_regressao_simples.py
"""
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.formula.api as smf

from comum import RESULTADOS, br, carregar, leia, pct, titulo

# ---------------------------------------------------------------------------
titulo("Lição 2.1. Conhecendo os dados: salário e educação (base WAGE1)")
d = carregar("wage1")
print(f"Pessoas na base: {len(d)}")
print(f"Salário por hora (wage): média US$ {br(d.wage.mean(), 2)}, mínimo {br(d.wage.min(), 2)}, máximo {br(d.wage.max(), 2)}")
print(f"Anos de estudo (educ):    média {br(d.educ.mean(), 2)} anos, mínimo {d.educ.min()}, máximo {d.educ.max()}")
leia("Cada linha é um trabalhador americano entrevistado em 1976. 'wage' é quanto ele ganha")
leia(f"por hora, em dólares da época; 'educ' é quantos anos estudou. O trabalhador médio ganha")
leia(f"US$ {br(d.wage.mean(), 2)} por hora e estudou {br(d.educ.mean(), 1)} anos (12 anos = ensino médio completo nos EUA).")

# ---------------------------------------------------------------------------
titulo("Lição 2.2. Achando a reta de MQO 'na mão'")
x, y = d.educ, d.wage
b1 = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
b0 = y.mean() - b1 * x.mean()
print(f"Inclinação  b1 = soma[(x - média x)(y - média y)] / soma[(x - média x)^2] = {br(b1, 4)}")
print(f"Intercepto  b0 = média y - b1 * média x = {br(y.mean(), 3)} - {br(b1, 4)} * {br(x.mean(), 3)} = {br(b0, 4)}")
m = smf.ols("wage ~ educ", data=d).fit()
print(f"Conferindo com o statsmodels: intercepto {br(m.params['Intercept'], 4)}, inclinação {br(m.params['educ'], 4)}")
print(f"Equação estimada: salário previsto = {br(b0, 2)} + {br(b1, 2)} * educ")
leia(f"Inclinação: cada ano a mais de estudo está associado a US$ {br(b1, 2)} a mais por hora, em média.")
leia(f"Como o salário médio é US$ {br(y.mean(), 2)}, isso é cerca de {pct(b1 / y.mean(), 0)} do salário médio por ano de estudo.")
leia(f"Intercepto: o salário previsto para quem tem ZERO anos de estudo seria US$ {br(b0, 2)}, negativo,")
leia(f"o que não faz sentido. Ele só existe para posicionar a reta: só {(d.educ == 0).sum()} pessoas da base")
leia("têm educ = 0, então a reta não 'sabe' nada sobre esse ponto. Não interprete interceptos fora dos dados.")

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(x + np.random.default_rng(1).uniform(-0.2, 0.2, len(x)), y, s=10, alpha=0.4, label="um trabalhador")
grade = np.linspace(0, 18, 50)
ax.plot(grade, b0 + b1 * grade, color="C3", lw=2, label=f"reta de MQO: {br(b0, 2)} + {br(b1, 2)}·educ")
ax.scatter([x.mean()], [y.mean()], color="black", zorder=5, label="ponto das médias")
ax.set_xlabel("Anos de estudo (educ)")
ax.set_ylabel("Salário por hora (US$ de 1976)")
ax.set_title("A reta de MQO passa pelo meio da nuvem de pontos")
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(RESULTADOS / "fig1_reta_mqo.png", dpi=150)
print("Figura salva em resultados/fig1_reta_mqo.png")

# ---------------------------------------------------------------------------
titulo("Lição 2.3. Valores previstos e resíduos")
d["previsto"] = m.fittedvalues
d["residuo"] = m.resid
p = d.iloc[0]
anos = int(p.educ)
print(f"Primeira pessoa: educ = {anos}, salário real US$ {br(p.wage, 2)}, previsto US$ {br(p.previsto, 2)}, resíduo {br(p.residuo, 2)}")
leia(f"A reta previu US$ {br(p.previsto, 2)} para alguém com {anos} anos de estudo; essa pessoa ganha")
leia(f"US$ {br(p.wage, 2)}. O resíduo ({br(p.residuo, 2)}) é a diferença real - previsto: negativo quer dizer")
leia("que ela ganha menos do que a reta prevê para alguém com a mesma educação.")
print(f"Soma de todos os resíduos: {br(abs(d.residuo.sum()), 10)}")
print(f"Correlação entre educ e resíduo: {br(abs(np.corrcoef(d.educ, d.residuo)[0, 1]), 10)}")
print(f"Reta avaliada na média de educ: {br(b0 + b1 * x.mean(), 4)}  |  média do salário: {br(y.mean(), 4)}")
leia("Três propriedades que o MQO garante SEMPRE, por construção: (1) os resíduos somam zero,")
leia("(2) os resíduos não têm correlação com x, (3) a reta passa pelo ponto (média de x, média de y).")
leia("Elas não são descobertas sobre os dados: são consequência de como o MQO escolhe a reta.")

# ---------------------------------------------------------------------------
titulo("Lição 2.4. R²: que fração da variação a reta explica?")
sqt = ((y - y.mean()) ** 2).sum()
sqe = ((d.previsto - y.mean()) ** 2).sum()
sqr = (d.residuo ** 2).sum()
print(f"SQT (variação total do salário)   = {br(sqt, 1)}")
print(f"SQE (variação explicada pela reta) = {br(sqe, 1)}")
print(f"SQR (variação que sobra no resíduo) = {br(sqr, 1)}")
print(f"SQE + SQR = {br(sqe + sqr, 1)}   R² = SQE/SQT = {br(sqe / sqt, 3)}  (statsmodels: {br(m.rsquared, 3)})")
leia(f"A educação 'explica' {pct(m.rsquared, 1)} da variação dos salários entre as pessoas. Os outros")
leia(f"{pct(1 - m.rsquared, 1)} vêm de tudo que não está na reta: experiência, habilidade, sorte, região...")
leia("R² baixo NÃO quer dizer que a inclinação esteja errada; quer dizer só que outras coisas também importam.")

# ---------------------------------------------------------------------------
titulo("Lição 2.5. Mudar a unidade muda os números, não a conclusão")
d["wage_centavos"] = 100 * d.wage
d["educ_meses"] = 12 * d.educ
m_c = smf.ols("wage_centavos ~ educ", data=d).fit()
m_m = smf.ols("wage ~ educ_meses", data=d).fit()
print(f"Salário em dólares, educ em anos:   inclinação {br(m.params['educ'], 4)}  R² {br(m.rsquared, 3)}")
print(f"Salário em CENTAVOS, educ em anos:  inclinação {br(m_c.params['educ'], 2)}  R² {br(m_c.rsquared, 3)}")
print(f"Salário em dólares, educ em MESES:  inclinação {br(m_m.params['educ_meses'], 4)}  R² {br(m_m.rsquared, 3)}")
leia(f"Multiplicar y por 100 multiplica o coeficiente por 100 ({br(m_c.params['educ'], 1)} centavos = US$ {br(m.params['educ'], 2)}).")
leia(f"Medir x em meses divide o coeficiente por 12 (US$ {br(m_m.params['educ_meses'], 3)} por mês de estudo).")
leia("O R² não muda: a relação entre as variáveis é a mesma, só a régua mudou. Sempre confira a unidade!")

# ---------------------------------------------------------------------------
titulo("Lição 2.6. Logaritmo: efeitos em porcentagem")
m_log = smf.ols("np.log(wage) ~ educ", data=d).fit()
b = m_log.params["educ"]
print(f"log(salário) = {br(m_log.params['Intercept'], 3)} + {br(b, 4)} * educ     R² {br(m_log.rsquared, 3)}")
leia(f"Com log no y, 100 × coeficiente ≈ variação PERCENTUAL: cada ano de estudo está associado a um")
leia(f"salário cerca de {pct(b)} maior. Isso é o famoso 'retorno da educação'.")
leia(f"A conta exata é exp({br(b, 4)}) - 1 = {pct(np.exp(b) - 1, 2)}; a aproximação 100 × coef. funciona bem para coeficientes pequenos.")
leia(f"Diferença para a Lição 2.2: lá cada ano somava US$ {br(m.params['educ'], 2)} fixos; aqui cada ano soma {pct(b)},")
leia("então o ganho em dólares é maior para quem já ganha mais. É um formato que costuma combinar melhor com salários.")

c = carregar("ceosal1")
m_ll = smf.ols("lsalary ~ lsales", data=c).fit()
e = m_ll.params["lsales"]
print(f"\nBase CEOSAL1 (209 presidentes de empresas): log(salário) = {br(m_ll.params['Intercept'], 3)} + {br(e, 3)} * log(vendas)")
leia(f"Com log nos DOIS lados, o coeficiente é uma ELASTICIDADE: vendas 1% maiores estão associadas a um")
leia(f"salário do presidente {br(e, 2)}% maior. Vendas 10% maiores: salário cerca de {br(10 * e, 1)}% maior.")

# ---------------------------------------------------------------------------
titulo("Lição 2.7. O MQO acerta 'em média': uma simulação")
# Aqui NÓS criamos a população, então sabemos o valor verdadeiro da inclinação.
rng = np.random.default_rng(2026)
BETA0, BETA1, N, REPETICOES = 1.0, 0.5, 100, 2000
estimativas = []
for _ in range(REPETICOES):
    xs = rng.uniform(8, 18, N)
    us = rng.normal(0, 3, N)  # erro com média zero e sem relação com x
    ys = BETA0 + BETA1 * xs + us
    estimativas.append(np.polyfit(xs, ys, 1)[0])
estimativas = np.array(estimativas)
print(f"Inclinação verdadeira: {br(BETA1, 3)}")
print(f"Média das {REPETICOES} estimativas: {br(estimativas.mean(), 3)}   desvio-padrão: {br(estimativas.std(), 3)}")
print(f"Menor e maior estimativa: {br(estimativas.min(), 3)} e {br(estimativas.max(), 3)}")
leia("Cada amostra de 100 pessoas dá uma estimativa diferente (às vezes bem longe de 0,5), mas a")
leia(f"MÉDIA delas fica em {br(estimativas.mean(), 3)}, praticamente o valor verdadeiro. Isso é o que significa o")
leia("MQO ser NÃO VIESADO: ele não erra sistematicamente para cima nem para baixo.")
leia(f"O desvio-padrão ({br(estimativas.std(), 3)}) mede o quanto uma estimativa costuma errar; numa amostra real,")
leia("ele é estimado pelo ERRO-PADRÃO que aparece na saída da regressão.")
leia("Atenção: isso só vale porque criamos um erro sem relação com x (hipótese RLS.4). A parte 4 do guia")
leia("mostra o que acontece quando essa hipótese falha.")

fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(estimativas, bins=40, color="C0", alpha=0.8)
ax.axvline(BETA1, color="C3", lw=2, label=f"valor verdadeiro = {br(BETA1, 1)}")
ax.set_xlabel("Inclinação estimada em cada amostra")
ax.set_ylabel("Número de amostras")
ax.set_title(f"{REPETICOES} amostras, {REPETICOES} estimativas: centradas no valor verdadeiro")
ax.legend()
fig.tight_layout()
fig.savefig(RESULTADOS / "fig2_simulacao_nao_viesado.png", dpi=150)
print("Figura salva em resultados/fig2_simulacao_nao_viesado.png")

# ---------------------------------------------------------------------------
titulo("Lição 2.8. Erro-padrão da inclinação")
sigma = np.sqrt(sqr / (len(d) - 2))
ep = sigma / np.sqrt(((x - x.mean()) ** 2).sum())
print(f"sigma-chapéu (desvio-padrão estimado do erro) = raiz(SQR / (n - 2)) = {br(sigma, 3)}")
print(f"erro-padrão da inclinação = sigma / raiz(soma[(x - média x)^2]) = {br(ep, 4)}  (statsmodels: {br(m.bse['educ'], 4)})")
leia(f"sigma = {br(sigma, 2)}: a reta costuma errar o salário de uma pessoa em cerca de US$ {br(sigma, 2)} por hora.")
leia(f"Erro-padrão = {br(ep, 3)}: a inclinação de US$ {br(b1, 2)} poderia mudar uns US$ {br(ep, 2)} com outra amostra.")
leia(f"Regra prática: inclinação ± 2 erros-padrão = de {br(b1 - 2 * ep, 2)} a {br(b1 + 2 * ep, 2)}. O intervalo está longe de zero,")
leia("então a associação positiva entre estudo e salário não parece obra do acaso (o cap. 4 formaliza isso).")
leia("Pela fórmula, o erro-padrão cai quando o erro é pequeno (sigma) e quando x varia muito na amostra.")
