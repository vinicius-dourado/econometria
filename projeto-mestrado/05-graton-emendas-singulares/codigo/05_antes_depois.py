"""Passo 5: a execução das emendas singulares mudou com a impositividade?

Só linhas exatas (a execução da linha é a da emenda), só deputados, 2002 e 2004-2020.
Três medidas, em proporção do valor aprovado, limitadas a 1 por deputado e ano:
  empenhado; pago no próprio ano; pago até o ano seguinte (no ano + restos a pagar de t+1).
O "liquidado" do artigo não serve aqui: até 2014 ele é igual ao empenhado em todas as linhas.
Corte: 2014, primeiro ano com execução obrigatória (LDO 2014, Lei 12.919/2013, art. 52).
Saídas: resultados/serie_anual.csv, tab5_antes_depois.md, tab6_selecao.md.
"""
import warnings

import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
from scipy.stats import t as tdist
from scipy.stats import ttest_ind

from comum import DADOS, INSUMOS, RESULTADOS, br

warnings.filterwarnings("ignore")
CORTE = 2014
MED = {"tx_emp": "Empenhado", "tx_pago": "Pago no ano", "tx_pago1": "Pago até o ano seguinte"}
pt = lambda p: "<0,001" if p < .001 else br(p)

P = pd.read_csv(INSUMOS / "painel_deputado_ano.csv", dtype={"deputado_id": str})
E = P[P.valor_e.gt(0) & P.ano.ne(2003)].copy()
E["tx_emp"] = (E.emp_e / E.valor_e).clip(0, 1)
E["tx_pago"] = (E.pago_e / E.valor_e).clip(0, 1)
E["tx_pago1"] = ((E.pago_e + E.rp_t1_e) / E.valor_e).clip(0, 1)
E["pos"] = (E.ano >= CORTE).astype(int)
E["id"] = E.deputado_id.astype(int)

# ------------------------------------------------------------------ 1. série por ano
def linha(g):
    r = {"deputados": len(g), "emendas": int(g.n_e.sum()), "valor_mi": g.valor_e.sum() / 1e6}
    for m in MED:
        r[m] = g[m].mean() if g[m].notna().any() else np.nan
        r["dp_" + m] = g[m].std()
    r["zero_empenho"] = (g.tx_emp <= 0).mean()
    for c, n in ((1, "col"), (0, "fora")):
        for m in MED:
            r[f"{m}_{n}"] = g.loc[g.coligacao == c, m].mean()
    return pd.Series(r)
S = E.groupby("ano").apply(linha, include_groups=False)

# inclinação de cada ano: quanto a taxa muda entre quem votou 0% e 100% com o governo; e coligação - fora
for m in MED:
    for x in ("apoio_t1", "coligacao"):
        b = {}
        for a, g in E.dropna(subset=[m, x]).groupby("ano"):
            if g[x].std() > 0 and g[x].sum() > 30:
                b[a] = np.polyfit(g[x], g[m], 1)[0]
        S[f"b_{x}_{m}"] = pd.Series(b)
S.round(4).to_csv(RESULTADOS / "serie_anual.csv")
pd.set_option("display.width", 250)
print(S[["deputados", "emendas", "valor_mi"] + list(MED) + ["dp_tx_emp", "dp_tx_pago1", "zero_empenho"]].round(3).to_string())
print(S[[c for c in S if c.startswith("b_")]].round(3).to_string())

# ------------------------------------------------------------------ 2. antes x depois
L = ["### Tabela 5: execução das emendas singulares antes (2002, 2004-2013) e depois (2014-2020) da regra", "",
     "Médias simples dos anos. Cada ano conta uma vez, porque a regra varia por ano, e não por deputado.", "",
     "| Medida | Antes | Depois | Diferença | p (Welch, anos) | Depois, sem 2014-2015 |", "|---|---|---|---|---|---|"]
def comp(s, nome, esc=100, casas=1):
    s = s.dropna()
    a, d, d2 = s[s.index < CORTE], s[s.index >= CORTE], s[s.index >= 2016]
    p = ttest_ind(a, d, equal_var=False).pvalue
    L.append(f"| {nome} | {br(esc*a.mean(),casas)} | {br(esc*d.mean(),casas)} | {br(esc*(d.mean()-a.mean()),casas)} | {pt(p)} | {br(esc*d2.mean(),casas)} |")
for m, n in MED.items():
    comp(S[m], f"{n} (% do aprovado)")
comp(S.zero_empenho, "Deputados sem nada empenhado (%)")
for m, n in MED.items():
    comp(S["dp_" + m], f"Desigualdade entre deputados: desvio-padrão do {n.lower()} (p.p.)")
for m, n in MED.items():
    comp(S[f"b_apoio_t1_{m}"], f"{n}: 100% contra 0% de votos com o governo (p.p.)")
for m, n in MED.items():
    comp(S[f"b_coligacao_{m}"], f"{n}: coligação menos os demais, até 2018 (p.p.)")

# ------------------------------------------------------------------ 3. painel com efeitos fixos
L += ["", "### Tabela 5b: painel deputado x ano, efeitos fixos de deputado e de ano", "",
      "Coeficientes em pontos percentuais (erro-padrão agrupado por deputado; p). 2002 e 2004-2018: em 2019-2020 o governo não tinha coligação de partidos.", "",
      "| Variável | " + " | ".join(MED.values()) + " |", "|---|---|---|---|"]
D = E[E.ano <= 2018].copy()
D["apoio_pos"], D["col_pos"] = D.apoio_t1 * D.pos, D.coligacao * D.pos
V = {"apoio_t1": "Votos com o governo (0 a 1), antes", "apoio_pos": "... mudança depois de 2014",
     "coligacao": "Partido na coligação, antes", "col_pos": "... mudança depois de 2014"}
R = {}
for m in MED:
    c = D.dropna(subset=[m] + list(V)).set_index(["id", "ano"])
    R[m] = PanelOLS(c[m], c[list(V)].astype(float), entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
for v, n in V.items():
    L.append(f"| {n} |" + "".join(f" {br(100*r.params[v],1)} ({br(100*r.std_errors[v],1)}; {pt(r.pvalues[v])}) |" for r in R.values()))
L.append("| Deputado-anos |" + "".join(f" {int(r.nobs)} |" for r in R.values()))
(RESULTADOS / "tab5_antes_depois.md").write_text("\n".join(L) + "\n")
print("\n" + "\n".join(L))

# ------------------------------------------------------------------ 4. a escolha singular x plural mudou?
e = pd.read_parquet(DADOS / "estagio1.parquet")
e = e[e.deputado]
s = e.groupby("ano").agg(singular=("singular", "mean"), municipio=("municipio", "mean"), saude=("saude", "mean"))
s["valor_singular"] = e[e.singular].groupby("ano").valor.sum() / e.groupby("ano").valor.sum()
# parcela singular com a composição (município, área, UF) fixa
import statsmodels.formula.api as smf
r = smf.ols("singular ~ C(ano) + municipio + urbanismo + lazer + saude + C(SGL_UF)", e.assign(singular=e.singular.astype(float))).fit()
s["ajustada"] = [s.singular.iloc[0] + r.params.get(f"C(ano)[T.{a}]", 0) for a in s.index]
s.round(4).to_csv(RESULTADOS / "selecao_anual.csv")
M = ["### Tabela 6: a parcela de emendas singulares mudou com a regra?", "",
     "| Ano | Singulares (% das emendas) | Singulares (% do valor) | Com a composição fixa (%) | Para município (%) | Saúde (%) |", "|---|---|---|---|---|---|"]
M += [f"| {a} | {br(100*x.singular,1)} | {br(100*x.valor_singular,1)} | {br(100*x.ajustada,1)} | {br(100*x.municipio,1)} | {br(100*x.saude,1)} |" for a, x in s.iterrows()]
for c, n in (("singular", "sem ajuste"), ("ajustada", "com a composição fixa")):
    t = s.index.to_numpy() - CORTE
    X = np.column_stack([np.ones(len(s)), t, t >= 0, t * (t >= 0)]).astype(float)
    y = s[c].to_numpy()
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    u = y - X @ b
    V_ = np.linalg.inv(X.T @ X) * (u @ u) / (len(y) - 4)
    p = 2 * tdist.sf(abs(b[2] / V_[2, 2] ** .5), len(y) - 4)
    M.append(("\n" if n == "sem ajuste" else "\n") + f"Tendência até 2013 ({n}): {br(100*b[1],1)} p.p. por ano. Salto em 2014 além da tendência: {br(100*b[2],1)} p.p. (p = {pt(p)}).")
(RESULTADOS / "tab6_selecao.md").write_text("\n".join(M) + "\n")
print("\n" + "\n".join(M))

# ------------------------------------------------------------------ 5. a queda do prêmio foi em 2014 ou já vinha antes?
Q = ["### Tabela 8: o prêmio político caiu em 2014 ou já vinha caindo?", "",
     "Regressão com um ponto por ano: tendência até 2013, salto em 2014 e mudança de tendência. Em pontos percentuais.", "",
     "| Prêmio (inclinação de cada ano) | Tendência por ano até 2013 (p) | Previsto para 2014 pela tendência | Observado em 2014 | Salto em 2014 (p) |", "|---|---|---|---|---|"]
for c, n in (("b_apoio_t1_tx_emp", "Empenhado, votos com o governo"), ("b_apoio_t1_tx_pago1", "Pago até o ano seguinte, votos com o governo"),
             ("b_coligacao_tx_emp", "Empenhado, coligação"), ("b_coligacao_tx_pago1", "Pago até o ano seguinte, coligação")):
    y = 100 * S[c].dropna()
    t = y.index.to_numpy() - CORTE
    X = np.column_stack([np.ones(len(y)), t, t >= 0, t * (t >= 0)]).astype(float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y.to_numpy() - X @ b
    ep = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (u @ u) / (len(y) - 4))
    p = 2 * tdist.sf(abs(b / ep), len(y) - 4)
    Q.append(f"| {n} | {br(b[1],1)} ({pt(p[1])}) | {br(b[0],1)} | {br(y[CORTE],1)} | {br(b[2],1)} ({pt(p[2])}) |")
(RESULTADOS / "tab8_tendencia.md").write_text("\n".join(Q) + "\n")
print("\n" + "\n".join(Q))
