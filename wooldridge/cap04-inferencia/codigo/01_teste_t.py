"""Capítulo 4 do Wooldridge, seções 4.1 a 4.2: o teste t.

Cada lição imprime um resultado e, logo abaixo (linhas que começam com "->"),
o que ele quer dizer. Leia junto com as partes 2 e 3 do GUIA.md.

Uso: python codigo/01_teste_t.py
"""
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.formula.api as smf
from scipy import stats

from comum import RESULTADOS, br, carregar, leia, p_br, pct, titulo

# ---------------------------------------------------------------------------
titulo("Lição 4.1. Por que a estatística t segue uma distribuição conhecida (simulação)")
# Criamos uma população em que sabemos a verdade: y = 1 + 0,5 x + u, com u normal.
# Tiramos 10.000 amostras de 30 pessoas e, em cada uma, calculamos
# t = (b1 - 0,5) / erro-padrão(b1).
rng = np.random.default_rng(42)
n, beta1, reps = 30, 0.5, 10_000
ts = np.empty(reps)
for r in range(reps):
    x = rng.normal(10, 2, n)
    y = 1 + beta1 * x + rng.normal(0, 3, n)
    X = np.column_stack([np.ones(n), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ b
    s2 = resid @ resid / (n - 2)
    ep = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    ts[r] = (b[1] - beta1) / ep
gl = n - 2
c = stats.t.ppf(0.975, gl)
print(f"Amostras: {reps}, cada uma com n = {n}. Graus de liberdade = n - 2 = {gl}")
print(f"Média das 10.000 estatísticas t: {br(ts.mean(), 3)}   desvio-padrão: {br(ts.std(), 3)}")
print(f"Valor crítico de 5% bicaudal da t com {gl} gl: {br(c, 3)}")
print(f"Fração das amostras com |t| > {br(c, 3)}: {pct((np.abs(ts) > c).mean(), 2)}")
leia("Em cada amostra calculamos 'quantos erros-padrão a estimativa ficou longe da verdade'. Esse número")
leia("se espalha em volta de zero com um formato conhecido: a distribuição t de Student (curva da figura 1).")
leia(f"Como a curva é conhecida, sabemos que só 5% das amostras dão |t| maior que {br(c, 2)}. Na simulação,")
leia(f"foram {pct((np.abs(ts) > c).mean(), 1)}: bate. É isso que permite testar hipóteses: se num estudo real a")
leia("estatística t der, digamos, 4, isso seria muito raro caso a hipótese fosse verdadeira.")
leia("Para a curva ser exatamente a t, o livro pede a hipótese RLM.6: o erro u tem distribuição normal.")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(ts, bins=80, density=True, color="#9bb7d4", label="10.000 estatísticas t simuladas")
grade = np.linspace(-5, 5, 400)
ax.plot(grade, stats.t.pdf(grade, gl), color="#1f3b5c", lw=2, label=f"distribuição t com {gl} gl")
for lado in (grade[grade > c], grade[grade < -c]):
    ax.fill_between(lado, stats.t.pdf(lado, gl), color="#c0392b", alpha=0.6)
ax.axvline(c, color="#c0392b", ls="--", lw=1)
ax.axvline(-c, color="#c0392b", ls="--", lw=1)
ax.text(c + 0.1, 0.3, f"+{br(c, 2)}", color="#c0392b")
ax.text(-c - 0.95, 0.3, f"−{br(c, 2)}", color="#c0392b")
ax.set_xlim(-5, 5)
ax.set_xlabel("estatística t = (estimativa − valor verdadeiro) / erro-padrão")
ax.set_ylabel("densidade")
ax.set_title("Em vermelho, os 5% de casos mais extremos: a região de rejeição")
ax.legend(loc="upper left", fontsize=9)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig1_distribuicao_t.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
titulo("Lição 4.2. Teste unilateral: a experiência aumenta o salário? (Exemplo 4.1, base WAGE1)")
w = carregar("wage1")
m = smf.ols("np.log(wage) ~ educ + exper + tenure", data=w).fit()
for v in ["educ", "exper", "tenure"]:
    print(f"{v:>6}: coeficiente {br(m.params[v], 4)}   erro-padrão {br(m.bse[v], 4)}   t = {br(m.tvalues[v], 2)}")
gl = int(m.df_resid)
c5, c1 = stats.t.ppf(0.95, gl), stats.t.ppf(0.99, gl)
t_exp = m.tvalues["exper"]
print(f"n = {int(m.nobs)}, graus de liberdade = {gl}")
print(f"Valores críticos unilaterais: 5% -> {br(c5, 3)}   1% -> {br(c1, 3)}")
leia("Hipótese nula H0: beta_exper = 0 (a experiência não tem efeito, com educ e tenure fixos).")
leia("Hipótese alternativa H1: beta_exper > 0 (efeito positivo). É 'unilateral' porque só olhamos um lado.")
leia(f"t = coeficiente / erro-padrão = {br(m.params['exper'], 4)} / {br(m.bse['exper'], 4)} = {br(t_exp, 2)}.")
leia(f"A estimativa está {br(t_exp, 2)} erros-padrão acima de zero.")
leia(f"Regra: rejeitar H0 se t > valor crítico. {br(t_exp, 2)} > {br(c5, 3)} e {br(t_exp, 2)} > {br(c1, 3)}:")
leia("rejeitamos H0 a 5% e também a 1%. Dizemos que exper é 'estatisticamente maior que zero'.")
leia(f"Na prática: 1 ano a mais de experiência -> salário {pct(m.params['exper'], 2)} maior. Estatisticamente claro,")
leia("mas pequeno: 10 anos de experiência valem uns 4%, menos que meio ano de estudo.")
leia(f"Com {gl} graus de liberdade, a t é quase igual à normal: os críticos são os da normal (1,645 e 2,326).")

# ---------------------------------------------------------------------------
titulo("Lição 4.3. Teste bilateral e p-valor: faltar às aulas reduz a nota? (Exemplo 4.3, base GPA1)")
g = carregar("gpa1")
m3 = smf.ols("colGPA ~ hsGPA + ACT + skipped", data=g).fit()
gl3 = int(m3.df_resid)
c5b = stats.t.ppf(0.975, gl3)
c1b = stats.t.ppf(0.995, gl3)
print(f"n = {int(m3.nobs)}, graus de liberdade = {gl3}. Valores críticos bilaterais: 5% -> {br(c5b, 3)}   1% -> {br(c1b, 3)}")
for v in ["hsGPA", "ACT", "skipped"]:
    print(f"{v:>8}: coef {br(m3.params[v], 4)}   EP {br(m3.bse[v], 4)}   t = {br(m3.tvalues[v], 2)}"
          f"   p-valor = {p_br(m3.pvalues[v])}")
print(f"R² = {br(m3.rsquared, 3)}")
leia("Bilateral: H0: beta = 0 contra H1: beta != 0 (diferente de zero, para qualquer lado).")
leia(f"Rejeitamos H0 a 5% se |t| > {br(c5b, 2)}. O valor crítico é maior que no unilateral porque os 5% se")
leia("dividem entre as duas pontas da curva (2,5% em cada).")
leia(f"hsGPA: |t| = {br(m3.tvalues['hsGPA'], 2)} > {br(c1b, 2)}, significante até a 1%.")
leia(f"ACT: |t| = {br(m3.tvalues['ACT'], 2)} < {br(c5b, 2)}. NÃO rejeitamos H0: com hsGPA e faltas constantes, o ACT não")
leia("tem efeito distinguível de zero. 'Não rejeitar' NÃO quer dizer 'provar que é zero'.")
leia(f"skipped (aulas perdidas por semana): cada aula a menos por semana -> nota {br(-m3.params['skipped'], 3)} maior.")
leia(f"|t| = {br(abs(m3.tvalues['skipped']), 2)}: significante até a 1%.")
leia("p-valor: a probabilidade de ver um |t| tão grande quanto o obtido SE H0 fosse verdadeira. É o menor")
leia(f"nível de significância em que H0 seria rejeitada. Para ACT, p = {br(m3.pvalues['ACT'], 3)}: se o ACT não")
leia(f"tivesse efeito nenhum, um |t| de {br(abs(m3.tvalues['ACT']), 2)} ou mais aconteceria em {pct(m3.pvalues['ACT'], 0)} das amostras. Nada raro.")
leia("Regra prática: p < 0,05 -> rejeita a 5%; p < 0,01 -> rejeita a 1%.")

# ---------------------------------------------------------------------------
titulo("Lição 4.4. Teste unilateral do outro lado: escolas maiores vão pior? (Exemplo 4.2, base MEAP93)")
e = carregar("meap93")
nivel = smf.ols("math10 ~ totcomp + staff + enroll", data=e).fit()
logs = smf.ols("math10 ~ np.log(totcomp) + np.log(staff) + np.log(enroll)", data=e).fit()
gl4 = int(nivel.df_resid)
c4 = stats.t.ppf(0.05, gl4)
print(f"n = {int(nivel.nobs)}, gl = {gl4}. Valor crítico unilateral de 5% (lado esquerdo): {br(c4, 3)}")
print(f"Modelo em nível: enroll coef {br(nivel.params['enroll'], 5)}   EP {br(nivel.bse['enroll'], 5)}"
      f"   t = {br(nivel.tvalues['enroll'], 2)}   R² {br(nivel.rsquared, 4)}")
print(f"Modelo em log:   log(enroll) coef {br(logs.params['np.log(enroll)'], 3)}   EP {br(logs.bse['np.log(enroll)'], 3)}"
      f"   t = {br(logs.tvalues['np.log(enroll)'], 2)}   R² {br(logs.rsquared, 4)}")
p_unil = stats.t.cdf(logs.tvalues["np.log(enroll)"], gl4)
print(f"p-valor unilateral do modelo em log: {br(p_unil, 3)}")
leia("math10 = % de alunos da 10ª série aprovados no exame de matemática; totcomp = remuneração anual média")
leia("dos professores (US$); staff = funcionários por mil alunos; enroll = número de matrículas.")
leia("H0: beta_enroll = 0 contra H1: beta_enroll < 0 (escolas maiores, pior desempenho).")
leia(f"Em nível: t = {br(nivel.tvalues['enroll'], 2)} não é menor que {br(c4, 2)}: não rejeitamos H0 a 5%. Mesmo se fosse,")
leia(f"o efeito é minúsculo: 100 alunos a mais -> {br(100 * nivel.params['enroll'], 3)} ponto percentual na taxa de aprovação.")
leia(f"Em log: t = {br(logs.tvalues['np.log(enroll)'], 2)} < {br(c4, 2)}: rejeitamos H0 a 5% (p unilateral = {br(p_unil, 3)}).")
leia(f"Leitura nível-log: matrícula 10% maior -> taxa de aprovação {br(-logs.params['np.log(enroll)'] / 10, 2)} ponto percentual menor.")
leia("Moral: a conclusão de um teste pode depender da forma funcional escolhida. O R² do modelo em log é um")
leia("pouco maior, o que favorece levemente essa versão.")

# ---------------------------------------------------------------------------
titulo("Lição 4.5. Testar se beta é igual a um número diferente de zero (Exemplos 4.4 e 4.5)")
cp = carregar("campus")
mc = smf.ols("np.log(crime) ~ np.log(enroll)", data=cp).fit()
b, ep = mc.params["np.log(enroll)"], mc.bse["np.log(enroll)"]
t1 = (b - 1) / ep
glc = int(mc.df_resid)
print(f"CAMPUS: log(crime) = {br(mc.params['Intercept'], 2)} + {br(b, 3)} log(enroll)   n = {int(mc.nobs)}, R² {br(mc.rsquared, 3)}")
print(f"EP = {br(ep, 3)}.  t para H0: beta = 1  ->  ({br(b, 3)} - 1) / {br(ep, 3)} = {br(t1, 2)}")
print(f"Valor crítico unilateral 5% ({glc} gl): {br(stats.t.ppf(0.95, glc), 3)}   p-valor unilateral: {br(1 - stats.t.cdf(t1, glc), 4)}")
leia("crime = crimes no campus por ano; enroll = número de alunos da universidade. Modelo log-log: o")
leia(f"coeficiente é uma elasticidade. Universidade 1% maior -> {br(b, 2)}% mais crimes.")
leia("A pergunta interessante NÃO é 'beta = 0?' (é óbvio que mais alunos trazem mais crimes), e sim 'beta = 1?':")
leia("o crime cresce mais que proporcionalmente ao tamanho? H0: beta = 1 contra H1: beta > 1.")
leia("A estatística t geral é (estimativa - valor da hipótese) / erro-padrão. O t que o computador")
leia(f"imprime ({br(mc.tvalues['np.log(enroll)'], 2)}) testa só beta = 0 e não serve aqui.")
leia(f"t = {br(t1, 2)} > {br(stats.t.ppf(0.95, glc), 2)}: rejeitamos H0 a 5%. Há indício de que o crime cresce mais rápido que a")
leia("universidade. Cuidado: o modelo não controla por mais nada (polícia, localização...).")

h = carregar("hprice2")
mh = smf.ols("np.log(price) ~ np.log(nox) + np.log(dist) + rooms + stratio", data=h).fit()
bn, en = mh.params["np.log(nox)"], mh.bse["np.log(nox)"]
tn = (bn + 1) / en
glh = int(mh.df_resid)
print(f"\nHPRICE2: coeficiente de log(nox) = {br(bn, 3)}, EP = {br(en, 3)}, n = {int(mh.nobs)}, R² {br(mh.rsquared, 3)}")
print(f"t para H0: beta = -1  ->  ({br(bn, 3)} - (-1)) / {br(en, 3)} = {br(tn, 3)}   p-valor bilateral: {br(2 * (1 - stats.t.cdf(abs(tn), glh)), 3)}")
leia("price = valor mediano das casas de um bairro de Boston; nox = poluição do ar (óxido nitroso).")
leia(f"Elasticidade estimada: poluição 1% maior -> casas {br(-bn, 2)}% mais baratas, com quartos, distância")
leia("aos empregos e alunos por professor constantes. Um estudo anterior dizia que a elasticidade é -1.")
leia(f"|t| = {br(abs(tn), 2)}, muito menor que 1,96: os dados são compatíveis com -1. Não rejeitamos H0.")

# ---------------------------------------------------------------------------
titulo("Lição 4.6. Significância estatística não é significância econômica (Exemplos 4.6 e 4.7)")
k = carregar("401k")
mk = smf.ols("prate ~ mrate + age + totemp", data=k).fit()
print(f"401K (n = {int(mk.nobs)}): totemp coef {br(mk.params['totemp'], 5)}   EP {br(mk.bse['totemp'], 6)}"
      f"   t = {br(mk.tvalues['totemp'], 2)}   p = {p_br(mk.pvalues['totemp'])}")
print(f"                mrate  coef {br(mk.params['mrate'], 3)}     EP {br(mk.bse['mrate'], 3)}     t = {br(mk.tvalues['mrate'], 2)}")
leia("prate = % de funcionários que aderem ao plano de previdência; totemp = funcionários da empresa.")
leia(f"totemp é estatisticamente significante (|t| = {br(abs(mk.tvalues['totemp']), 1)}). Mas qual o tamanho? 10.000 funcionários")
leia(f"a mais -> adesão {br(-10_000 * mk.params['totemp'], 2)} ponto percentual menor. Para uma empresa crescer 10 mil")
leia("funcionários, a mudança na adesão é modesta. Com amostras grandes, até efeitos pequenos ficam 'significantes'.")
leia("Sempre olhe o tamanho do coeficiente, em unidades que façam sentido, além do t.")

j = carregar("jtrain")
j87 = j[(j.year == 1987) & (j.union == 0)].copy()  # empresas sem sindicato, como no livro
mj = smf.ols("np.log(scrap) ~ hrsemp + np.log(sales) + np.log(employ)", data=j87).fit()
glj = int(mj.df_resid)
pj = mj.pvalues["hrsemp"]
print(f"\nJTRAIN 1987, empresas sem sindicato (n = {int(mj.nobs)}): hrsemp coef {br(mj.params['hrsemp'], 4)}   EP {br(mj.bse['hrsemp'], 4)}"
      f"   t = {br(mj.tvalues['hrsemp'], 2)}   p bilateral = {br(pj, 3)}   p unilateral = {br(pj / 2, 3)}")
leia("scrap = taxa de refugo (peças defeituosas por 100); hrsemp = horas de treinamento por funcionário.")
leia(f"Efeito econômico grande: 10 horas a mais de treinamento -> refugo cerca de {br(-10 * mj.params['hrsemp'] * 100, 0)}% menor.")
leia(f"Mas a amostra é pequena (n = {int(mj.nobs)}) e o erro-padrão é grande: t = {br(mj.tvalues['hrsemp'], 2)}, p unilateral = {br(pj / 2, 2)}.")
leia(f"Contra H1: beta < 0, o valor crítico de 10% com {glj} gl é {br(stats.t.ppf(0.10, glj), 2)}: o t fica perto, mas não passa.")
leia("Não rejeitamos H0 a 10% nem a 5%. O efeito pode ser importante, mas os dados não têm precisão para afirmar.")
leia("Este é o caso oposto ao do 401K: efeito grande e 'não significante'.")
