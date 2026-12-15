"""Gabarito dos exercícios do capítulo 4 (seção 6 do GUIA.md).

Tente resolver sozinho antes de rodar. Uso: python codigo/04_exercicios_gabarito.py
"""
import numpy as np
import statsmodels.formula.api as smf
from scipy import stats

from comum import br, carregar, leia, p_br, pct, titulo


def linha(m, v, rot=None, casas=4):
    print(f"  {rot or v:>16}: coef {br(m.params[v], casas)}   EP {br(m.bse[v], casas)}"
          f"   t = {br(m.tvalues[v], 2)}   p = {p_br(m.pvalues[v])}")


# ---------------------------------------------------------------------------
titulo("Exercício 1 (cap. 4, C1). Gastos de campanha e votos (base VOTE1)")
v = carregar("vote1")
m = smf.ols("voteA ~ np.log(expendA) + np.log(expendB) + prtystrA", data=v).fit()
print(f"n = {int(m.nobs)}, R² = {br(m.rsquared, 3)}")
for var, rot in [("np.log(expendA)", "log(expendA)"), ("np.log(expendB)", "log(expendB)"), ("prtystrA", "prtystrA")]:
    linha(m, var, rot)
b1, b2 = m.params["np.log(expendA)"], m.params["np.log(expendB)"]
leia(f"(i) beta1/100: gasto de A 1% maior -> {br(b1 / 100, 3)} ponto percentual a mais de votos para A.")
leia(f"    Gasto de A 10% maior -> ~{br(b1 / 10, 2)} ponto percentual a mais.")
leia("(ii) 'Um aumento de 1% no gasto de A é compensado por 1% no de B' quer dizer beta1 + beta2 = 0 (beta2 = -beta1).")
leia(f"(iii) Os dois gastos são muito significantes e têm sinais opostos: {br(b1, 2)} e {br(b2, 2)}. Somam {br(b1 + b2, 3)}, perto de zero.")
v["dif"] = np.log(v.expendB) - np.log(v.expendA)
mr = smf.ols("voteA ~ np.log(expendA) + dif + prtystrA", data=v).fit()
print("Reparametrizando: voteA ~ log(expendA) + [log(expendB) - log(expendA)] + prtystrA")
linha(mr, "np.log(expendA)", "theta = b1 + b2")
leia(f"(iv) theta = {br(mr.params['np.log(expendA)'], 3)}, t = {br(mr.tvalues['np.log(expendA)'], 2)}, p = {br(mr.pvalues['np.log(expendA)'], 2)}:")
leia("    não rejeitamos H0. Os dados são compatíveis com efeitos iguais e opostos dos gastos dos dois candidatos.")

# ---------------------------------------------------------------------------
titulo("Exercício 2 (cap. 4, C2). Salário inicial de quem se forma em Direito (base LAWSCH85)")
d = carregar("lawsch85")
f = "np.log(salary) ~ LSAT + GPA + np.log(libvol) + np.log(cost) + rank"
m = smf.ols(f, data=d).fit()
print(f"n = {int(m.nobs)} (de {len(d)} faculdades), R² = {br(m.rsquared, 3)}")
for var in ["LSAT", "GPA", "np.log(libvol)", "np.log(cost)", "rank"]:
    linha(m, var, var.replace("np.", ""), 5)
leia(f"(i) H0: beta_rank = 0. t = {br(m.tvalues['rank'], 2)}: rejeitamos com folga. Cada posição pior no ranking ->")
leia(f"    salário inicial {pct(-m.params['rank'], 2)} menor. Cair 20 posições -> ~{pct(-20 * m.params['rank'], 0)} a menos.")
fj = m.f_test("LSAT = 0, GPA = 0")
leia(f"(ii) LSAT sozinho não é significante a 5% (p = {br(m.pvalues['LSAT'], 3)}); GPA é (p = {br(m.pvalues['GPA'], 4)}).")
leia(f"    Juntos: F = {br(float(fj.fvalue), 2)}, p = {p_br(float(fj.pvalue))}. Conjuntamente significantes.")
d2 = d.dropna(subset=["LSAT", "GPA", "libvol", "cost", "rank", "salary", "clsize", "faculty"])
ir = smf.ols(f + " + clsize + faculty", data=d2).fit()
re = smf.ols(f, data=d2).fit()
q, gl = 2, int(ir.df_resid)
F = ((re.ssr - ir.ssr) / q) / (ir.ssr / gl)
leia(f"(iii) Mesma amostra para os dois modelos (n = {int(ir.nobs)}): F = {br(F, 2)}, p = {br(1 - stats.f.cdf(F, q, gl), 3)}.")
leia("    Não rejeitamos H0: tamanho da turma e do corpo docente não acrescentam nada, dados os outros fatores.")
leia("(iv) Fatores que influenciam o ranking e não estão no modelo: reputação dos professores, pesquisa publicada,")
leia("    rede de ex-alunos, região, taxa de aprovação no exame da Ordem (bar exam).")

# ---------------------------------------------------------------------------
titulo("Exercício 3 (cap. 4, C3). Um quarto a mais com 150 pés² (base HPRICE1)")
h = carregar("hprice1")
m = smf.ols("np.log(price) ~ sqrft + bdrms", data=h).fit()
linha(m, "sqrft", casas=6)
linha(m, "bdrms")
theta = 150 * m.params["sqrft"] + m.params["bdrms"]
leia(f"(i) theta1 = 150·beta1 + beta2 = {br(theta, 4)}: um quarto novo de 150 pés² (~14 m²) -> preço ~{pct(theta)} maior.")
leia("(ii) beta2 = theta1 - 150·beta1. Substituindo: log(price) = beta0 + beta1(sqrft - 150·bdrms) + theta1·bdrms + u.")
h["aux"] = h.sqrft - 150 * h.bdrms
mr = smf.ols("np.log(price) ~ aux + bdrms", data=h).fit()
ci = mr.conf_int().loc["bdrms"]
print(f"  Regressão reparametrizada: coef de bdrms = theta1 = {br(mr.params['bdrms'], 4)}   EP = {br(mr.bse['bdrms'], 4)}")
leia(f"(iii) EP(theta1) = {br(mr.bse['bdrms'], 4)}. IC 95%: [{br(ci[0], 4)} ; {br(ci[1], 4)}], ou seja, de {pct(ci[0])} a {pct(ci[1])}.")

# ---------------------------------------------------------------------------
titulo("Exercício 4 (cap. 4, C5). Beisebol sem rbisyr (base MLB1)")
b = carregar("mlb1")
m = smf.ols("np.log(salary) ~ years + gamesyr + bavg + hrunsyr", data=b).fit()
linha(m, "hrunsyr")
leia(f"(i) Sem rbisyr, o coeficiente de hrunsyr sobe de 0,0144 para {br(m.params['hrunsyr'], 4)} e o t vai de 0,90 para")
leia(f"    {br(m.tvalues['hrunsyr'], 2)}: agora é muito significante. Sem a variável 'gêmea', ele não precisa mais dividir o crédito.")
b["runsyr"] = b.runs / b.years
b["sbasesyr"] = b.sbases / b.years
m2 = smf.ols("np.log(salary) ~ years + gamesyr + bavg + hrunsyr + runsyr + fldperc + sbasesyr", data=b).fit()
for var in ["bavg", "hrunsyr", "runsyr", "fldperc", "sbasesyr"]:
    linha(m2, var, casas=5)
leia("(ii) runsyr (corridas por ano) é significante; fldperc (aproveitamento defensivo) e sbasesyr (bases")
leia("    roubadas por ano) não são, individualmente.")
fj = m2.f_test("bavg = 0, fldperc = 0, sbasesyr = 0")
leia(f"(iii) Teste conjunto de bavg, fldperc e sbasesyr: F = {br(float(fj.fvalue), 2)}, p = {br(float(fj.pvalue), 3)}.")
leia("    Não rejeitamos H0: dadas as outras, essas três não explicam o salário.")

# ---------------------------------------------------------------------------
titulo("Exercício 5 (cap. 4, C6). Experiência geral vale o mesmo que tempo de empresa? (base WAGE2)")
w = carregar("wage2")
m = smf.ols("np.log(wage) ~ educ + exper + tenure", data=w).fit()
for var in ["educ", "exper", "tenure"]:
    linha(m, var)
w["total"] = w.exper + w.tenure
mr = smf.ols("np.log(wage) ~ educ + exper + total", data=w).fit()
ci = mr.conf_int().loc["exper"]
leia("(i) H0: beta_exper = beta_tenure. Reparametrize: theta = beta_exper - beta_tenure; troque tenure por exper + tenure.")
linha(mr, "exper", "theta")
leia(f"(ii) theta = {br(mr.params['exper'], 4)}, IC 95% [{br(ci[0], 4)} ; {br(ci[1], 4)}]. O intervalo contém zero:")
leia("    não rejeitamos H0 a 5%. Um ano a mais de experiência geral rende o mesmo que um ano a mais na empresa atual.")

# ---------------------------------------------------------------------------
titulo("Exercício 6 (cap. 4, C8). Riqueza financeira de quem mora sozinho (base 401KSUBS)")
k = carregar("401ksubs")
s = k[k.fsize == 1].copy()
print(f"Domicílios de uma pessoa: {len(s)}")
m = smf.ols("nettfa ~ inc + age", data=s).fit()
for var in ["Intercept", "inc", "age"]:
    linha(m, var)
leia("nettfa = riqueza financeira líquida e inc = renda anual, ambas em mil dólares; age = idade.")
leia(f"(ii) Com a mesma idade, US$ 1.000 a mais de renda -> riqueza {br(1000 * m.params['inc'], 0)} dólares maior. Com a mesma renda,")
leia(f"    1 ano a mais de idade -> riqueza US$ {br(1000 * m.params['age'], 0)} maior. Nada surpreendente: os dois sinais são positivos.")
leia(f"(iii) Intercepto {br(m.params['Intercept'], 2)}: riqueza prevista para renda 0 e idade 0. Ninguém tem isso: sem interpretação.")
t_age = (m.params["age"] - 1) / m.bse["age"]
p_age = stats.t.cdf(t_age, m.df_resid)
leia(f"(iv) H0: beta_age = 1 contra H1: beta_age < 1. t = ({br(m.params['age'], 3)} - 1) / {br(m.bse['age'], 3)} = {br(t_age, 2)},")
leia(f"    p unilateral = {br(p_age, 3)}. Não rejeitamos a 1% (mas rejeitaríamos a 5%).")
ms = smf.ols("nettfa ~ inc", data=s).fit()
leia(f"(v) Só com a renda, o coeficiente é {br(ms.params['inc'], 3)}, quase igual a {br(m.params['inc'], 3)}. Pela fórmula do viés de")
leia(f"    variável omitida, isso acontece porque renda e idade quase não andam juntas nesta amostra (correlação {br(s[['inc', 'age']].corr().iloc[0, 1], 3)}).")
