"""Capítulo 4 do Wooldridge, seções 4.3 e 4.4: intervalos de confiança e
testes sobre uma combinação de parâmetros.

Cada lição imprime um resultado e, logo abaixo (linhas que começam com "->"),
o que ele quer dizer. Leia junto com a parte 4 do GUIA.md.

Uso: python codigo/02_intervalo_confianca.py
"""
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.formula.api as smf
from scipy import stats

from comum import RESULTADOS, br, carregar, leia, p_br, pct, titulo

# ---------------------------------------------------------------------------
titulo("Lição 4.7. Intervalo de confiança de 95% (Exemplo 4.8, base RDCHEM)")
r = carregar("rdchem")
m = smf.ols("np.log(rd) ~ np.log(sales) + profmarg", data=r).fit()
gl = int(m.df_resid)
c = stats.t.ppf(0.975, gl)
print(f"n = {int(m.nobs)} empresas químicas, gl = {gl}, valor crítico t(97,5%) = {br(c, 3)}")
ic = m.conf_int(0.05)
for v, nome in [("np.log(sales)", "log(sales)"), ("profmarg", "profmarg")]:
    b, ep = m.params[v], m.bse[v]
    print(f"{nome:>10}: coef {br(b, 4)}   EP {br(ep, 4)}   IC 95% = {br(b, 4)} ± {br(c, 3)} × {br(ep, 4)}"
          f" = [{br(ic.loc[v, 0], 4)} ; {br(ic.loc[v, 1], 4)}]")
leia("rd = gasto anual em pesquisa e desenvolvimento (P&D), sales = vendas anuais, profmarg = lucro como % das vendas.")
leia("Receita do intervalo: estimativa ± (valor crítico) × (erro-padrão). Com muitos gl, o crítico é ~1,96 ≈ 2:")
leia("é a 'regra das 2 vezes o erro-padrão' do guia anterior, agora com o número exato.")
b_s = m.params["np.log(sales)"]
leia(f"log(sales): vendas 1% maiores -> P&D {br(b_s, 2)}% maior. O intervalo [{br(ic.loc['np.log(sales)', 0], 2)} ; "
     f"{br(ic.loc['np.log(sales)', 1], 2)}] não contém 0")
leia("(rejeitamos beta = 0 a 5%, bilateral) e contém 1 (não rejeitamos que P&D cresça na mesma proporção das vendas).")
leia(f"profmarg: o intervalo [{br(ic.loc['profmarg', 0], 3)} ; {br(ic.loc['profmarg', 1], 3)}] contém 0: a margem de lucro não tem")
leia("efeito distinguível de zero a 5%. Regra geral: se o valor de H0 está FORA do IC de 95%, rejeitamos H0 a 5%")
leia("no teste bilateral. Se está DENTRO, não rejeitamos.")
leia("O que '95%' quer dizer: o procedimento acerta em 95% das amostras (ver a Lição 4.8). NÃO quer dizer que")
leia("há 95% de probabilidade de o valor verdadeiro estar neste intervalo específico: ou está, ou não está.")

# ---------------------------------------------------------------------------
titulo("Lição 4.8. O que '95% de confiança' quer dizer (simulação com 100 amostras)")
rng = np.random.default_rng(7)
n, beta1, reps = 40, 0.5, 100
intervalos = []
for _ in range(reps):
    x = rng.normal(10, 2, n)
    y = 1 + beta1 * x + rng.normal(0, 3, n)
    X = np.column_stack([np.ones(n), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b
    ep = np.sqrt(res @ res / (n - 2) * np.linalg.inv(X.T @ X)[1, 1])
    cc = stats.t.ppf(0.975, n - 2)
    intervalos.append((b[1] - cc * ep, b[1], b[1] + cc * ep))
acertos = sum(lo <= beta1 <= hi for lo, _, hi in intervalos)
print(f"Valor verdadeiro: beta1 = {br(beta1, 1)}. Intervalos de 95% que contêm o valor verdadeiro: {acertos} de {reps}")
leia("Tiramos 100 amostras da mesma população e calculamos um IC de 95% em cada. Cada amostra dá um")
leia(f"intervalo diferente; {acertos} deles 'pegaram' o valor verdadeiro e {reps - acertos} erraram (em vermelho na figura 2).")
leia("Na prática temos uma amostra só, e não sabemos se ela é uma das que acertam. A confiança é no método.")

fig, ax = plt.subplots(figsize=(8, 5))
for i, (lo, b, hi) in enumerate(intervalos):
    cor = "#1f3b5c" if lo <= beta1 <= hi else "#c0392b"
    ax.plot([lo, hi], [i, i], color=cor, lw=1.4)
    ax.plot(b, i, "o", color=cor, ms=2.5)
ax.axvline(beta1, color="black", ls="--", lw=1)
ax.set_yticks([])
ax.set_xlabel("inclinação estimada e seu intervalo de 95%")
ax.set_ylabel("100 amostras diferentes")
ax.set_title(f"{acertos} de 100 intervalos contêm o valor verdadeiro (linha tracejada, 0,5)")
fig.tight_layout()
fig.savefig(RESULTADOS / "fig2_cobertura_intervalos.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
titulo("Lição 4.9. Faculdade de 2 anos vale o mesmo que universidade? (seção 4.4, base TWOYEAR)")
t = carregar("twoyear")
m2 = smf.ols("lwage ~ jc + univ + exper", data=t).fit()
p = m2.params
print(f"log(salário) = {br(p['Intercept'], 3)} + {br(p['jc'], 4)} jc + {br(p['univ'], 4)} univ + {br(p['exper'], 4)} exper"
      f"   n = {int(m2.nobs)}, R² = {br(m2.rsquared, 3)}")
print(f"Erros-padrão: jc {br(m2.bse['jc'], 4)}   univ {br(m2.bse['univ'], 4)}   exper {br(m2.bse['exper'], 5)}")
leia("jc = anos em faculdade de 2 anos (junior college, cursos curtos); univ = anos em universidade de 4 anos;")
leia(f"exper = meses de experiência. Cada ano de jc -> salário ~{pct(p['jc'])} maior; cada ano de univ -> ~{pct(p['univ'])}.")
leia("Pergunta: um ano de jc vale MENOS que um ano de univ? H0: beta_jc = beta_univ contra H1: beta_jc < beta_univ.")

theta = p["jc"] - p["univ"]
V = m2.cov_params()
ep_theta = np.sqrt(V.loc["jc", "jc"] + V.loc["univ", "univ"] - 2 * V.loc["jc", "univ"])
t_theta = theta / ep_theta
gl2 = int(m2.df_resid)
print(f"\nCaminho 1, fórmula: theta = b_jc - b_univ = {br(theta, 4)}")
print(f"EP(theta) = raiz[Var(b_jc) + Var(b_univ) - 2 Cov(b_jc, b_univ)] = {br(ep_theta, 4)}")
print(f"t = {br(theta, 4)} / {br(ep_theta, 4)} = {br(t_theta, 2)}   p-valor unilateral = {br(stats.t.cdf(t_theta, gl2), 4)}")
leia("A diferença entre dois coeficientes tem seu próprio erro-padrão. Ele NÃO é a soma dos erros-padrão:")
leia("precisa da covariância entre as duas estimativas, que o statsmodels guarda em .cov_params().")

t["totcoll"] = t.jc + t.univ
m3 = smf.ols("lwage ~ jc + totcoll + exper", data=t).fit()
print(f"\nCaminho 2, reparametrizar: lwage ~ jc + totcoll + exper, com totcoll = jc + univ")
print(f"Coeficiente de jc = {br(m3.params['jc'], 4)}   EP = {br(m3.bse['jc'], 4)}   t = {br(m3.tvalues['jc'], 2)}")
leia("Truque do livro: troque univ por totcoll = jc + univ (anos totais de ensino superior). Agora o coeficiente")
leia("de jc é exatamente theta = beta_jc - beta_univ, e o computador já dá o erro-padrão. Mesmo resultado.")
ci_t = m3.conf_int().loc["jc"]
leia(f"theta = {br(theta, 4)}: um ano de jc vale cerca de {br(-100 * theta, 1)} ponto percentual MENOS que um ano de universidade.")
p_un = stats.t.cdf(t_theta, gl2)
leia(f"t = {br(t_theta, 2)}. Crítico unilateral de 5%: {br(stats.t.ppf(0.05, gl2), 3)}; de 10%: {br(stats.t.ppf(0.10, gl2), 3)}.")
leia(f"Não rejeitamos H0 a 5%, mas rejeitamos a 10% (p unilateral = {br(p_un, 3)}). IC 95% de theta:")
leia(f"[{br(ci_t[0], 4)} ; {br(ci_t[1], 4)}], que contém zero. Há algum indício de que jc rende menos, e a diferença é pequena:")
leia("em termos econômicos, os dois tipos de ensino rendem quase o mesmo por ano.")
