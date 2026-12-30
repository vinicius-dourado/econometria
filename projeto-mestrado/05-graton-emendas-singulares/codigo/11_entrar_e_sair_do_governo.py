"""Passo 11: o mesmo deputado espera menos quando o partido dele está no governo?

Emendas individuais da saúde (fundo a fundo), 2014 a 2026. Compara cada deputado com ele mesmo, antes e depois de o
partido entrar ou sair do governo, e desconta a data do empenho, a ação e a modalidade."""
import importlib
import os
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from comum import RESULTADOS, br, sigla

p10 = importlib.import_module("10_quem_recebe_antes")
CHAMBER = p10.c01.CHAMBER
F = "2026-12-31"
# Partidos com pasta de partido (coluna partido_pasta dos gabinetes do Ipea; ministro por escolha pessoal não conta).
# Saída de ministro para disputar eleição (abril de 2018, 2022, 2026) não é saída do partido.
GOVERNO = {
    "PT": [("2011-01-01", "2016-05-12"), ("2023-01-01", F)], "PCDOB": [("2011-01-01", "2016-05-12"), ("2023-01-01", F)],
    "PDT": [("2011-01-01", "2016-05-12"), ("2023-01-01", F)], "MDB": [("2011-01-01", "2019-01-01"), ("2023-01-01", F)],
    "PSD": [("2013-05-08", "2019-01-01"), ("2023-01-01", F)], "PTB": [("2015-01-01", "2019-01-01")],
    "PSDB": [("2016-05-12", "2017-12-14")], "DEM": [("2016-05-12", "2019-01-01")],
    "PSB": [("2016-05-12", "2017-05-21"), ("2023-01-01", F)], "CIDADANIA": [("2016-05-12", "2017-05-22")],
    "PL": [("2013-04-03", "2019-01-01"), ("2021-04-06", "2023-01-01")], "PSL": [("2019-01-01", "2019-11-12")],
    "REPUBLICANOS": [("2012-03-02", "2016-03-30"), ("2016-05-12", "2019-01-01"), ("2021-02-12", "2023-01-01"), ("2023-09-13", F)],
    "PP": [("2012-02-02", "2016-04-13"), ("2016-05-12", "2019-01-01"), ("2021-08-04", "2023-01-01"), ("2023-09-13", "2025-09-02")],
    "UNIAO": [("2023-01-01", "2025-09-02")], "PSOL": [("2023-01-01", F)], "REDE": [("2023-01-01", F)]}
TROCAS = ["2016-05-12", "2019-01-01", "2023-01-01"]
NOMES_GOV = ["Dilma", "Temer", "Bolsonaro", "Lula 3"]


def sig(s):
    return sigla(s).replace("Ã", "A").replace("*", "")


def no_governo(partido, data, tabela=GOVERNO):
    r = np.zeros(len(data))
    for p, ivs in tabela.items():
        m = (partido == p).to_numpy()
        for a, b in ivs:
            r[m & (data >= pd.Timestamp(a)).to_numpy() & (data < pd.Timestamp(b)).to_numpy()] = 1
    return r


def base():
    f = p10.c01.gold("emendas/fato_parte")
    f = f[(f.rp == 6) & f.regime.eq("fundo_a_fundo") & (f.valor_reservado > 0) & f.dt_reserva.notna() & f.ano_emenda.notna()].copy()
    f["aut"], f["ano"] = p10.cod(f.autor_cod), f.ano_emenda.astype(int)
    pa = p10.c01.gold("emendas/ponte_autor_ano")
    pa = pa.assign(aut=p10.cod(pa.autor_cod), ano=pa.ano.astype(int))[["aut", "ano", "deputado_id"]].dropna().drop_duplicates(["aut", "ano"])
    f = f.merge(pa, on=["aut", "ano"])
    f["r"] = pd.to_datetime(f.dt_reserva).astype("datetime64[ns]")
    f["p"] = pd.to_datetime(f.dt_deposito).fillna(pd.to_datetime(f.dt_primeiro_pagamento))
    h = pd.concat([pd.read_parquet(CHAMBER / f"dados/leg{k}/deputados_partidos.parquet") for k in (54, 55, 56, 57)
                   if os.path.exists(CHAMBER / f"dados/leg{k}/deputados_partidos.parquet")])
    h["ini"] = pd.to_datetime(h.dataInicio).astype("datetime64[ns]")
    h = h.assign(deputado_id=h.id.astype(str), partido=h.siglaPartido.map(sig)).sort_values("ini")[["deputado_id", "ini", "partido"]]
    f["deputado_id"] = f.deputado_id.astype(str)
    f = pd.merge_asof(f.sort_values("r"), h, left_on="r", right_on="ini", by="deputado_id").dropna(subset=["partido"])
    f = f[f.r >= "2014-01-01"]
    f["dias"] = (f.p - f.r).dt.days
    f = f[~(f.dias < 0)]
    f["em60"] = np.where(f.r + pd.Timedelta(days=60) <= p10.FIM, (f.dias <= 60) * 1.0, np.nan)
    f["mes"] = f.r.dt.strftime("%Y-%m")
    f["lote"] = f.mes + "_" + f.ano.astype(str) + "_" + f.acao_cod.astype(str) + "_" + f.modalidade_cod.astype(str)
    f = f[f.groupby("lote").lote.transform("size") >= 20].copy()
    # posição na fila do lote: 0 = primeiro a ser pago, 100 = último. Quem não foi pago fica no fim.
    k = f.dias.fillna(1e5).groupby(f.lote)
    f["fila"] = 100 * (k.rank(method="average") - 1) / (k.transform("size") - 1)
    f["gov"] = np.select([f.r < t for t in TROCAS], [0, 1, 2], 3)
    f["d"] = no_governo(f.partido, f.r)
    f["lv"] = np.log(f.valor_reservado)
    f["dep_gov"] = f.deputado_id + "_" + f["gov"].astype(str)
    f["n"] = 1.0
    return f


def celulas(f, y):
    """Desconta o lote e junta em deputado x mês x partido (com pesos), para as contas ficarem rápidas."""
    t = f.dropna(subset=[y]).copy()
    for v in (y, "lv"):
        t[v + "_"] = t[v] - t.groupby("lote")[v].transform("mean")
    c = t.groupby(["deputado_id", "dep_gov", "gov", "mes", "partido"]).agg(y=(y + "_", "mean"), lv=("lv_", "mean"), d=("d", "mean"),
                                                                       r=("r", "min"), n=("n", "sum")).reset_index()
    return c


def ef(c, xs, unidade, y="y"):
    """Efeitos fixos de unidade e mês, com pesos."""
    w = c.n.to_numpy()
    R = c[[y] + xs].to_numpy(float).copy()
    g = [pd.factorize(c[unidade])[0], pd.factorize(c.mes)[0]]
    ws = [np.bincount(k, w) for k in g]
    for _ in range(500):
        velho = R.copy()
        for k, s in zip(g, ws):
            R -= np.column_stack([np.bincount(k, w * R[:, j]) for j in range(R.shape[1])])[k] / s[k][:, None]
        if abs(R - velho).max() < 1e-7:
            break
    X = R[:, 1:]
    XX = np.linalg.pinv((X * w[:, None]).T @ X)
    b = XX @ ((X * w[:, None]).T @ R[:, 0])
    return b, (X * ((R[:, 0] - X @ b) * w)[:, None]), XX


def est(c, unidade, xs=("d", "lv"), grupo="partido", i=0):
    b, sc, XX = ef(c, list(xs), unidade)
    s = pd.DataFrame(sc).groupby(c[grupo].to_numpy()).sum().to_numpy()
    g = len(s)
    ep = (XX @ s.T @ s @ XX * g / (g - 1))[i, i] ** .5
    q = stats.t.ppf(.975, g - 1)
    return b[i], b[i] - q * ep, b[i] + q * ep, 2 * stats.t.sf(abs(b[i] / ep), g - 1)


def permuta(c, unidade, b0, n=499):
    """Sorteia entre os partidos os calendários de governo e refaz a conta: com que frequência sai algo tão grande?"""
    rng = np.random.default_rng(2026)
    ps = sorted(c.partido.unique())
    cal = [GOVERNO.get(p, []) for p in ps]
    k = 0
    for _ in range(n):
        o = rng.permutation(len(ps))
        t = c.assign(d=no_governo(c.partido, c.r, {ps[i]: cal[o[i]] for i in range(len(ps))}))
        k += abs(ef(t, ["d", "lv"], unidade)[0][0]) >= abs(b0)
    return (k + 1) / (n + 1)


def mudam(c, unidade):
    return int((c.groupby(unidade).d.agg(lambda s: s.max() - s.min()) > .5).sum())


EVENTOS = [("PSB e PPS saem (Temer)", ["PSB", "CIDADANIA"], "2017-05-21", "2016-05-12", "2019-01-01", -1),
           ("PSDB sai (Temer)", ["PSDB"], "2017-12-14", "2016-05-12", "2019-01-01", -1),
           ("PSL sai (Bolsonaro)", ["PSL"], "2019-11-12", "2019-01-01", "2023-01-01", -1),
           ("Republicanos, PL e PP entram (Bolsonaro)", ["REPUBLICANOS", "PL", "PP"], "2021-04-06", "2019-01-01", "2023-01-01", 1),
           ("PP e Republicanos entram (Lula 3)", ["PP", "REPUBLICANOS"], "2023-09-13", "2023-01-01", "2025-09-02", 1),
           ("União e PP anunciam saída (Lula 3)", ["UNIAO", "PP"], "2025-09-02", "2023-09-13", "2027-01-01", -1)]


def evento(c, partidos, data, ini, fim):
    """Diferença em diferenças de um evento: partidos do evento contra os demais, antes e depois, mesmo deputado."""
    s = c[(c.r >= ini) & (c.r < fim)].copy()
    s["d"] = s.partido.isin(partidos) * (s.r >= data) * 1.0
    r = est(s, "deputado_id", grupo="deputado_id")
    t = s[s.partido.isin(partidos)].assign(dep=lambda x: x.r >= data)
    n = int((t.groupby("deputado_id").dep.nunique() == 2).sum())
    return r, n


def grupos_2023(f):
    """Mesmos deputados, com emenda paga nos dois governos, pelo partido que tinham em fevereiro de 2023."""
    a = f[f["gov"] == 3].sort_values("r").drop_duplicates("deputado_id").set_index("deputado_id").partido
    s = f[f["gov"].isin([2, 3]) & f.deputado_id.isin(a.index)].copy()
    s = s[s.groupby("deputado_id")["gov"].transform("nunique") == 2]
    p = s.deputado_id.map(a)
    s["grupo"] = np.select([p.isin(["PT", "PCDOB", "PV"]), p.eq("PL")], ["PT, PCdoB e PV", "PL"], "Demais partidos")
    s["ar"], s["p23"] = s.r.dt.year, p
    return s


def por_partido(g, dv):
    """Um ponto por partido: mudança no voto com o governo contra mudança na fila, com permutação."""
    s = g.assign(ano=g.r.dt.year).merge(dv.dropna(), on=["deputado_id", "ano"], how="left")
    d = s.groupby(["p23", "deputado_id", "gov"]).agg(f=("fila", "mean"), v=("voto10", "mean")).unstack("gov").dropna()
    d.columns = ["f2", "f3", "v2", "v3"]
    t = d.groupby("p23").mean().assign(n=d.groupby("p23").size()).query("n >= 10")
    x, y = (t.v3 - t.v2).to_numpy(), (t.f3 - t.f2).to_numpy()
    x = x - x.mean()
    b = x @ y / (x @ x)
    rng = np.random.default_rng(2026)
    k = sum(abs(rng.permutation(x) @ y / (x @ x)) >= abs(b) for _ in range(9999))
    return t.assign(m=t.f3 - t.f2).sort_values("m"), b, (k + 1) / 10000


def tabelas(f, sorteios=299):
    cel = {y: celulas(f, y) for y in ("fila", "em60", "dias")}
    c0 = cel["fila"]
    bl = lambda c: c[c["gov"].isin([2, 3])]
    linhas = ["# Tabela 16. O mesmo deputado, com o partido dentro e fora do governo (individual da saúde, 2014 a 2026)", "",
              "Posição na fila: 0 = primeiro a receber entre os empenhos do mesmo mês, ação e modalidade; 100 = último. Negativo = recebe antes.",
              "Erros agrupados por partido. A permutação sorteia entre os partidos os calendários de governo.", "",
              "| Comparação | Posição na fila | IC 95% | p | p (permutação) | Pago em até 60 dias (p.p.) | p | Dias | p | Deputados que mudam |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    casos = [("Todas as mudanças", lambda c: c, "deputado_id"),
             ("Só entradas e saídas no mesmo governo", lambda c: c, "dep_gov"),
             ("Dilma para Temer (2016)", lambda c: c[c["gov"].isin([0, 1])], "deputado_id"),
             ("Temer para Bolsonaro (2019)", lambda c: c[c["gov"].isin([1, 2])], "deputado_id"),
             ("Bolsonaro para Lula (2023)", bl, "deputado_id"),
             ("Bolsonaro para Lula, sem o PL", lambda c: bl(c)[bl(c).partido.ne("PL")], "deputado_id"),
             ("Bolsonaro para Lula, sem PL e PT", lambda c: bl(c)[~bl(c).partido.isin(["PL", "PT"])], "deputado_id")]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        perm = [ex.submit(permuta, corta(c0), u, est(corta(c0), u)[0], sorteios) for _, corta, u in casos]
        perm = [x.result() for x in perm]
    for (nome, corta, u), pp in zip(casos, perm):
        r, e, d = (est(corta(cel[y]), u) for y in ("fila", "em60", "dias"))
        linhas.append(f"| {nome} | {br(r[0], 1)} | {br(r[1], 1)} a {br(r[2], 1)} | {br(r[3])} | {br(pp)} | {br(100 * e[0], 1)} | {br(e[3])} | "
                      f"{br(d[0], 1)} | {br(d[3])} | {mudam(corta(c0), u)} |")
    t = f[f["gov"] >= 2].assign(mun=f.municipio_ibge.astype(str) + "_" + f.ano.astype(str), lider=0, pres_comissao=0, grupo=f.partido)
    r, e = (p10.reg(t, y, ["lote", "deputado_id", "mun"], x="d") for y in ("fila", "em60"))
    linhas += ["", f"Bolsonaro para Lula, comparando também dentro do mesmo município e ano: {br(r[0], 1)} posições ({br(r[1], 1)} a {br(r[2], 1)}) "
               f"e {br(100 * e[0], 1)} p.p. em 60 dias ({br(100 * e[1], 1)} a {br(100 * e[2], 1)})."]
    linhas += ["", "## Entradas e saídas dentro de cada governo", "", "Partidos do evento contra os demais. Erros agrupados por deputado, "
               "que subestimam a incerteza porque são só um a três partidos por evento.", "",
               "| Evento | Data | Esperado | Posição na fila | IC 95% | p | Pago em até 60 dias (p.p.) | p | Deputados |", "|---|---|---|---|---|---|---|---|---|"]
    for nome, ps, data, a, b, sinal in EVENTOS:
        (r, n), (e, _) = evento(cel["fila"], ps, data, a, b), evento(cel["em60"], ps, data, a, b)
        linhas.append(f"| {nome} | {data} | {'recebe antes' if sinal > 0 else 'recebe depois'} | {br(r[0], 1)} | {br(r[1], 1)} a {br(r[2], 1)} | "
                      f"{br(r[3])} | {br(100 * e[0], 1)} | {br(e[3])} | {n} |")
    dv = p10.deputados().assign(deputado_id=lambda x: x.deputado_id.astype(str))[["deputado_id", "ano", "voto10"]]
    linhas += ["", "## Quando o voto muda: +10 p.p. de voto com o governo no ano anterior, com o partido no governo mantido fixo", "",
               "| Comparação | Posição na fila | p | Pago em até 60 dias (p.p.) | p | Dias | p |", "|---|---|---|---|---|---|---|"]
    v = {y: c.assign(ano=c.r.dt.year).merge(dv.dropna(), on=["deputado_id", "ano"]) for y, c in cel.items()}
    for nome, corta, u in (("Mesmo deputado, todos os governos", lambda c: c, "deputado_id"), ("Mesmo deputado, mesmo governo", lambda c: c, "dep_gov"),
                           ("Mesmo deputado, só Lula 3", lambda c: c[c["gov"] == 3], "deputado_id")):
        r, e, d = (est(corta(v[y]), u, ("voto10", "d", "lv")) for y in ("fila", "em60", "dias"))
        linhas.append(f"| {nome} | {br(r[0], 1)} | {br(r[3])} | {br(100 * e[0], 1)} | {br(e[3])} | {br(d[0], 1)} | {br(d[3])} |")
    (RESULTADOS / "tab16_mesmo_deputado.md").write_text("\n".join(linhas) + "\n")
    g = grupos_2023(f)
    pt, b, pv = por_partido(g, dv)
    linhas = ["# Tabela 18. Mudança de cada partido entre Bolsonaro e Lula 3, mesmos deputados", "",
              f"Inclinação: +10 p.p. de voto com o governo mudam a fila em {br(b, 1)} posições (permutação entre partidos, p = {br(pv)}; "
              f"{len(pt)} partidos com 10 ou mais deputados, cada um com o mesmo peso).", "",
              "| Partido (começo de 2023) | Deputados | Voto com Bolsonaro (%) | Voto com Lula (%) | Fila com Bolsonaro | Fila com Lula | Mudança |",
              "|---|---|---|---|---|---|---|"]
    linhas += [f"| {i} | {int(r.n)} | {br(10 * r.v2, 0)} | {br(10 * r.v3, 0)} | {br(r.f2, 1)} | {br(r.f3, 1)} | {br(r.f3 - r.f2, 1)} |"
               for i, r in pt.iterrows()]
    (RESULTADOS / "tab18_mudanca_por_partido.md").write_text("\n".join(linhas) + "\n")
    t = g.groupby(["grupo", "ar"]).agg(fila=("fila", "mean"), n=("fila", "size")).reset_index()
    q = g.groupby("grupo").deputado_id.nunique()
    w = t.pivot(index="ar", columns="grupo", values="fila")
    linhas = ["# Tabela 17. Posição média na fila dos mesmos deputados, antes e depois de 2023", "",
              "Deputados com emenda paga nos dois governos, pelo partido do começo de 2023. 0 = primeiro, 100 = último.", "",
              "| Ano | " + " | ".join(f"{k} ({q[k]} deputados)" for k in w) + " |", "|---|" + "---|" * w.shape[1]]
    linhas += [f"| {a} | " + " | ".join(br(x, 1) for x in r) + " |" for a, r in w.iterrows()]
    (RESULTADOS / "tab17_fila_por_ano.md").write_text("\n".join(linhas) + "\n")
    return w


def figura(w):
    fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=200)
    for k, cor in (("Demais partidos", "#9c9c9c"), ("PT, PCdoB e PV", "#f47230"), ("PL", "#257de0")):
        ax.plot(w.index, w[k], color=cor, lw=2.2, marker="o", ms=6, mec="white")
        ax.text(w.index[-1] + .15, w[k].iloc[-1], k, va="center", fontsize=9.5)
    ax.axvline(2022.5, color="#191919", lw=1, ls=(0, (4, 3)))
    ax.text(2022.42, 28.5, "Bolsonaro", ha="right", fontsize=9)
    ax.text(2022.58, 28.5, "Lula 3", ha="left", fontsize=9)
    ax.set_ylim(75, 25)
    ax.set_xlim(2018.8, 2027.6)
    ax.set_xticks(range(2019, 2027))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_ylabel("Posição na fila (mais alto = recebe antes)")
    ax.set_title("Os mesmos deputados trocam de lugar na fila quando muda o governo", loc="left", weight="bold", fontsize=11.5, pad=12)
    fig.text(.01, .005, "Emendas individuais da saúde. 0 = primeiro a receber, 100 = último, entre empenhos do mesmo mês, ação e modalidade.",
             fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, .03, 1, 1))
    fig.savefig(RESULTADOS / "fig5_fila_2023.png")


if __name__ == "__main__":
    figura(tabelas(base()))
    for n in ("tab16_mesmo_deputado", "tab17_fila_por_ano", "tab18_mudanca_por_partido"):
        print((RESULTADOS / f"{n}.md").read_text())
