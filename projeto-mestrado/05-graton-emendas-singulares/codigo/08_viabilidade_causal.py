"""Passo 8: que desenhos causais os dados permitem? Pilotos, e não resultados finais.

(a) Partidos que entram ou saem da coligação: o empenho dos seus deputados muda? E antes x depois de 2014?
(b) Emendas de bancada, sem execução obrigatória em 2014-2015: servem de grupo de comparação?
(c) Quão pequeno é o prêmio que os dados ainda permitem depois de 2014? (teste de equivalência)
A coligação varia por partido, então o erro-padrão é agrupado por partido, e não por deputado.
"""
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from comum import DADOS, INSUMOS, RESULTADOS, br

warnings.filterwarnings("ignore")
P = pd.read_csv(INSUMOS / "painel_deputado_ano.csv", dtype={"deputado_id": str})
P = P[P.valor_e.gt(0) & P.ano.ne(2003) & P.ano.le(2018)].copy()
P["emp"] = 100 * (P.emp_e / P.valor_e).clip(0, 1)
P["pago1"] = 100 * ((P.pago_e + P.rp_t1_e) / P.valor_e).clip(0, 1)
L = ["### Tabela 10: pilotos dos desenhos causais", "", "**(a) Entrada e saída da coligação.** Mudança no executado do mesmo deputado, no mesmo partido, de um ano para o outro.", ""]

# ------------------------------------------------------------------ (a) primeira diferença
A = P.sort_values("ano").copy()
B = A.assign(ano=A.ano + 1)[["ano", "deputado_id", "partido", "coligacao", "emp", "pago1"]]
D = A.merge(B, on=["ano", "deputado_id", "partido"], suffixes=("", "_a"))
D["d_col"] = D.coligacao - D.coligacao_a
D["d_emp"], D["d_pago1"] = D.emp - D.emp_a, D.pago1 - D.pago1_a
D["pos"] = (D.ano >= 2014).astype(int)
mov = D[D.d_col != 0].groupby(["ano", "partido"]).agg(muda=("d_col", "first"), deputados=("d_emp", "size")).reset_index()
print(mov.to_string(index=False))
L += ["| Resultado | Até 2013 | 2014-2018 | Diferença |", "|---|---|---|---|"]
for y, n in (("d_emp", "Empenhado (p.p.)"), ("d_pago1", "Pago até o ano seguinte (p.p.)")):
    r = smf.ols(f"{y} ~ d_col + d_col:pos + C(ano)", D).fit(cov_type="cluster", cov_kwds={"groups": D.partido.astype("category").cat.codes}, use_t=True)
    s = r.t_test("d_col + d_col:pos = 0")
    f = lambda c, e, p: f"{br(c,1)} (ep {br(e,1)}; p = {br(p)})"
    L.append(f"| {n} | {f(r.params['d_col'], r.bse['d_col'], r.pvalues['d_col'])} | {f(s.effect[0], s.sd.item(), float(s.pvalue))} | {f(r.params['d_col:pos'], r.bse['d_col:pos'], r.pvalues['d_col:pos'])} |")
# permutação: troca a trajetória de mudanças entre partidos, dentro de cada ano
rng = np.random.default_rng(1)
tab = D.groupby(["ano", "partido"]).agg(y=("d_emp", "sum"), n=("d_emp", "size"), x=("d_col", "first")).reset_index()
tab["m"] = tab.y / tab.n


def coef(t):
    out = []
    for pos in (0, 1):
        k = t[(t.ano >= 2014) == bool(pos)]
        xb = (k.x * k.n).groupby(k.ano).transform("sum") / k.n.groupby(k.ano).transform("sum")
        out.append((k.n * (k.x - xb) * k.m).sum() / (k.n * (k.x - xb) ** 2).sum())
    return out[1] - out[0]


obs = coef(tab)
sim = []
for _ in range(2000):
    t = tab.copy()
    t["x"] = t.groupby("ano").x.transform(lambda s: rng.permutation(s.to_numpy()))
    sim.append(coef(t))
L += ["", f"Partidos-ano que mudaram: {int((~mov.ano.ge(2014)).sum())} até 2013 e {int(mov.ano.ge(2014).sum())} depois. "
      f"Permutação das mudanças entre partidos: a diferença de {br(obs,1)} p.p. tem p = {br(np.mean(np.abs(sim) >= abs(obs)))}."]

# ------------------------------------------------------------------ (b) emendas de bancada
e = pd.read_parquet(DADOS / "estagio1.parquet")
b = e[e.COD_TIPO_AUTOR.eq("08") & e.n_na_linha.eq(1) & e["dot"].gt(0) & e.valor.ge(.99 * e["dot"])].copy()
b["t"] = (b.emp / b.valor).clip(0, 1)
i = e[e.exata & e.deputado & e.ano.ne(2003)].copy()
i["t"] = (i.emp / i.valor).clip(0, 1)
w = lambda x: 100 * (x.t * x.valor).groupby(x.ano).sum() / x.valor.groupby(x.ano).sum()
T = pd.DataFrame({"individual": w(i), "bancada": w(b)}).loc[2002:2020]
L += ["", "**(b) Empenhado, % do aprovado.** Individuais (obrigatórias desde 2014) e de bancada.", "",
      "| Ano | Individuais | Bancada |", "|---|---|---|"]
L += [f"| {a} | {br(x.individual,1)} | {br(x.bancada,1)} |" for a, x in T.iterrows()]

# ------------------------------------------------------------------ (c) equivalência
L += ["", "**(c) Quanto prêmio ainda cabe nos dados de 2014-2018?** Coligação menos os demais, com dummies de ano, erro agrupado por partido.", "",
      "| Resultado | Diferença (p.p.) | Intervalo de 90% |", "|---|---|---|"]
Q = P[P.ano >= 2014]
for y, n in (("emp", "Empenhado"), ("pago1", "Pago até o ano seguinte")):
    r = smf.ols(f"{y} ~ coligacao + C(ano)", Q).fit(cov_type="cluster", cov_kwds={"groups": Q.partido.astype("category").cat.codes}, use_t=True)
    lo, hi = r.conf_int(.10).loc["coligacao"]
    L.append(f"| {n} | {br(r.params['coligacao'],1)} | {br(lo,1)} a {br(hi,1)} |")
(RESULTADOS / "tab10_viabilidade_causal.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
