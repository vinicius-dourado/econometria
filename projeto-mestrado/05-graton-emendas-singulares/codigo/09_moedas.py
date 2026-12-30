"""Passo 09: o quadro das moedas. Quanto há em cada uma e para quem vai.

Lê o painel deputado x ano da pasta 01 (rode antes ../01-experimentos-caps-02-03/codigo/00_montar_painel.py)
e os totais por tipo de emenda (gold dim_emenda, resumidos no mesmo passo)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

from comum import PASTA, RESULTADOS, br

P01 = PASTA.parent / "01-experimentos-caps-02-03" / "dados"
P03 = PASTA.parent / "03-indice-custo-governo" / "insumos"
NOMES = {6: "individual", 7: "bancada", 8: "comissão", 9: "relator"}


def cesta():
    ipca = pd.read_csv(P03 / "ipca_mensal_bcb433.csv").sort_values(["ano", "mes"])
    ipca["indice"] = (1 + ipca.ipca_var_pct / 100).cumprod()
    fator = ipca.indice.iloc[-1] / ipca.groupby("ano").indice.mean()     # reais de nov/2026
    s = pd.read_csv(P01 / "siga_por_rp_ano.csv")
    t = {}
    for v in ("valor_empenhado", "valor_pago"):
        w = s.pivot(index="ano", columns="rp", values=v).reindex(columns=[6, 7, 8, 9])
        if w.max().max() > 1e6:
            w = w / 1e9
        t[v] = w.mul(fator.reindex(w.index), axis=0)
    e, p = t["valor_empenhado"], t["valor_pago"]
    livre = e[[8, 9]].sum(axis=1, min_count=1)
    linhas = ["# Tabela 11. A cesta de emendas, em R$ bilhões de novembro de 2026 (empenhado)", "",
              "| Ano | Individual | Bancada | Comissão | Relator | Total | Comissão + relator (% do total) | "
              "Individual: pago / empenhado (%) | Comissão + relator: pago / empenhado (%) |", "|---|---|---|---|---|---|---|---|---|"]
    for a in e.index:
        lv = livre[a]
        linhas.append(f"| {a} | " + " | ".join(br(e.loc[a, r], 1) for r in (6, 7, 8, 9)) +
                      f" | {br(e.loc[a].sum(), 1)} | {br(100 * lv / e.loc[a].sum(), 1)} | "
                      f"{br(100 * p.loc[a, 6] / e.loc[a, 6], 0)} | {br(100 * p.loc[a, [8, 9]].sum() / lv if lv == lv else lv, 0)} |")
    linhas += ["", "n/d não é zero: até 2019 as emendas de comissão não tinham marcador próprio e se misturavam às despesas "
               "comuns dos ministérios. 2026 está em curso."]
    (RESULTADOS / "tab11_cesta_moedas.md").write_text("\n".join(linhas) + "\n")
    return e


def painel():
    d = pd.read_parquet(P01 / "painel_deputado_ano.parquet")
    d = d[d.n_votos >= 20].sort_values("n_votos").drop_duplicates(["deputado_id", "ano"], keep="last")
    ant = d[["deputado_id", "ano", "apoio_gov"]].assign(ano=d.ano + 1).rename(columns={"apoio_gov": "apoio_ant"})
    d = d.merge(ant, on=["deputado_id", "ano"], how="left")
    d["apoio10"] = 10 * d.apoio_ant                 # 1 unidade = 10 pontos percentuais
    lim = d.groupby("ano").rp8_saude_mi.transform(lambda s: s.quantile(.99))
    d["rp8_corte"] = d.rp8_saude_mi.clip(upper=lim)
    return d


def reg(d, y, x, a, b, extra=""):
    s = d[d.ano.between(a, b)].dropna(subset=[y, x]).copy()
    s["g"] = s.partido.astype("category").cat.codes
    m = smf.ols(f"{y} ~ {x} + lider + pres_comissao + C(ano){extra}", s).fit(
        cov_type="cluster", cov_kwds={"groups": s.g}, use_t=True)
    lo, hi = m.conf_int().loc[x]
    return m.params[x], lo, hi, m.pvalues[x], s[y].mean(), len(s), s.g.nunique()


def premios(d):
    casos = [("Individual, empenhada (R$ mi)", "emendas_mi", 2024, 2025),
             ("Individual, paga no próprio ano (R$ mi)", "pago_no_ano_mi", 2024, 2025),
             ("Individual, dia em que metade foi paga", "dia_metade", 2024, 2025),
             ("Comissão na saúde, pedida (R$ mi)", "rp8_saude_mi", 2025, 2026),
             ("Idem, com o 1% maior aparado", "rp8_corte", 2025, 2026),
             ("Comissão, nº de emendas apoiadas", "apoios_rp8", 2024, 2026)]
    linhas = ["# Tabela 12. Quem recebe cada moeda no Lula 3 (deputado x ano)", "",
              "Cada linha é uma regressão com dummies de ano, líder e presidente de comissão. Erros agrupados por partido.", "",
              "| Moeda | Média | +10 p.p. de voto com o governo no ano anterior | IC 95% | p | % da média | "
              "Só dentro do partido | p | Partido com ministério | p | n |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    out = {}
    for nome, y, a, b in casos:
        c, lo, hi, p, med, n, _ = reg(d, y, "apoio10", a, b)
        w = reg(d, y, "apoio10", a, b, " + C(partido)")
        g = reg(d, y, "na_base", a, b)
        out[y] = (100 * c / med, 100 * lo / med, 100 * hi / med)
        linhas.append(f"| {nome} | {br(med, 1)} | {br(c, 2)} | {br(lo, 2)} a {br(hi, 2)} | {br(p)} | {br(100 * c / med, 1)}% | "
                      f"{br(w[0], 2)} | {br(w[3])} | {br(g[0], 2)} | {br(g[3])} | {n} |")
    (RESULTADOS / "tab12_premio_por_moeda.md").write_text("\n".join(linhas) + "\n")
    x = d[d.ano.isin([2025, 2026])]
    t = x.groupby("partido").agg(n=("deputado_id", "nunique"), voto=("apoio_gov", "mean"), base=("na_base", "mean"),
                                 rp8=("rp8_saude_mi", "mean"), mediana=("rp8_saude_mi", "median"))
    r6 = d[d.ano.eq(2025) & d.autorizado_mi.gt(0)].groupby("partido").emendas_mi.mean()
    t = t.join(r6).query("n >= 10").sort_values("voto", ascending=False)
    linhas = ["# Tabela 13. Por partido, 2025 e 2026 (partidos com 10 ou mais deputados)", "",
              "| Partido | Deputados | Voto com o governo (%) | Tempo com ministério (%) | Comissão na saúde, média (R$ mi por ano) | "
              "Mediana | Individual empenhada em 2025, por titular de cota (R$ mi) |", "|---|---|---|---|---|---|---|"]
    linhas += [f"| {i} | {int(r.n)} | {br(100 * r.voto, 0)} | {br(100 * r.base, 0)} | {br(r.rp8, 1)} | {br(r.mediana, 1)} | {br(r.emendas_mi, 1)} |"
               for i, r in t.iterrows()]
    (RESULTADOS / "tab13_moedas_por_partido.md").write_text("\n".join(linhas) + "\n")
    return out


def figura(e):
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=200)
    base = pd.Series(0.0, index=e.index)
    for r, cor, h in ((6, "#257de0", ""), (7, "#9c9c9c", ""), (8, "#f47230", ""), (9, "#191919", "")):
        v = e[r].fillna(0)
        ax.bar(e.index, v, bottom=base, color=cor, width=.72, edgecolor="white", linewidth=1.2, label=NOMES[r].capitalize())
        base += v
    ax.set_xticks(e.index)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_ylabel("R$ bilhões de nov/2026, empenhados")
    ax.set_title("As emendas de comissão cresceram, mas as individuais cresceram mais em valor", loc="left", fontsize=11.5, weight="bold", pad=28)
    ax.legend(ncol=4, frameon=False, loc="lower left", bbox_to_anchor=(-.01, 1.0), fontsize=9)
    fig.text(.01, .005, "Até 2019 as emendas de comissão não tinham marcador próprio e não aparecem. 2026 em curso. Fonte: SIGA Brasil.", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, .03, 1, 1))
    fig.savefig(RESULTADOS / "fig3_moedas.png")


if __name__ == "__main__":
    figura(cesta())
    premios(painel())
    for n in ("tab11_cesta_moedas", "tab12_premio_por_moeda", "tab13_moedas_por_partido"):
        print((RESULTADOS / f"{n}.md").read_text())
