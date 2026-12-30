"""Passo 10: entre pedidos parecidos, o governo empenha e paga antes os de quem vota com ele?

Compara dois dinheiros da saúde, na mesma régua: emendas de comissão (o Congresso escolhe quem entra) e
emendas individuais (o valor é direito do deputado). Nas duas, quem empenha e paga é o Ministério da Saúde.
Precisa do painel da pasta 01 (00_montar_painel.py) e da credencial de leitura do lake (GCS_SA_KEY_JSON)."""
import importlib.util
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from comum import DADOS, PASTA, RESULTADOS, br

P01 = PASTA.parent / "01-experimentos-caps-02-03"
spec = importlib.util.spec_from_file_location("comum01", P01 / "codigo" / "comum.py")
c01 = importlib.util.module_from_spec(spec)
sys.modules["comum01"] = c01
spec.loader.exec_module(c01)
SILVER = "dados-emendas-parlamentares/data/silver/emendas"
FIM = pd.Timestamp("2026-12-04")      # data da extração dos apoios


def silver(t, colunas=None):
    pasta = DADOS / "silver" / t
    if not list(pasta.glob("*.parquet")):
        import gcsfs
        fs = gcsfs.GCSFileSystem(token=c01._credencial_gcs())
        pasta.mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(x for x in fs.find(f"{SILVER}/{t}") if x.endswith(".parquet")):
            fs.get(f, str(pasta / f"{i}.parquet"))
    return pd.read_parquet(pasta, columns=colunas)


def doc(s):
    return s.astype(str).str.replace(r"\D", "", regex=True).str.zfill(14)


def cod(s):
    return s.astype(str).str.lstrip("0")


def deputados():
    d = pd.read_parquet(P01 / "dados" / "painel_deputado_ano.parquet")
    d = d[d.n_votos >= 20].sort_values("n_votos").drop_duplicates(["deputado_id", "ano"], keep="last")
    a = d[["deputado_id", "ano", "apoio_gov"]].assign(ano=d.ano + 1).rename(columns={"apoio_gov": "ant"})
    d = d[["deputado_id", "ano", "apoio_gov", "na_base", "lider", "pres_comissao", "partido"]].merge(a, on=["deputado_id", "ano"], how="left")
    d["voto10"] = 10 * d.ant
    return d.astype({"ano": int})


def comissao(d):
    s = c01.gold("emendas/ponte_emenda_solicitante_saude")
    s = s[s.valor_pedido > 0].copy()
    s["cnpj"], s["aut"] = doc(s.beneficiario_cnpj), cod(s.autor_cod)
    a = silver("portal_apoiamento")
    a = a[a.codigo_emenda.isin(s.codigo_emenda)].copy()
    a["cnpj"], a["aut"] = doc(a.favorecido_doc), cod(a.apoiador_cod)
    ne = silver("portal_ne", ["codigo_documento", "dt_emissao"]).drop_duplicates("codigo_documento").set_index("codigo_documento").dt_emissao
    pg = silver("portal_ne_pagamento", ["codigo_documento", "dt_pagamento", "estorno"])
    pg = pg[pg.codigo_documento.isin(a.empenho) & ~pg.estorno.astype(bool)].groupby("codigo_documento").dt_pagamento.min()
    a["r"], a["p"] = pd.to_datetime(a.empenho.map(ne)), pd.to_datetime(a.empenho.map(pg))
    k = ["codigo_emenda", "cnpj", "aut"]
    u = s.merge(a.groupby(k).agg(r=("r", "min"), p=("p", "min")).reset_index(), on=k, how="left")
    u = u[u.casa.eq("camara")].merge(d, left_on=["parlamentar_id", "ano"], right_on=["deputado_id", "ano"])
    u["d0"] = pd.to_datetime(u.dt_primeira_operacao)
    u["lv"], u["mun"] = np.log(u.valor_pedido), u.beneficiario_municipio_ibge.astype(str) + "_" + u.ano.astype(str)
    u["lote"] = u.codigo_emenda + "_" + u.d0.astype(str) + "_" + u.acao
    return tempos(u)


def individual(d):
    f = c01.gold("emendas/fato_parte")
    f = f[(f.rp == 6) & f.ano_emenda.between(2024, 2026) & f.regime.eq("fundo_a_fundo") & (f.valor_reservado > 0) & f.dt_reserva.notna()].copy()
    f["aut"], f["ano"] = cod(f.autor_cod), f.ano_emenda.astype(int)
    pa = c01.gold("emendas/ponte_autor_ano")
    pa = pa.assign(aut=cod(pa.autor_cod), ano=pa.ano.astype(int))[["aut", "ano", "deputado_id"]].dropna().drop_duplicates(["aut", "ano"])
    f = f.merge(pa, on=["aut", "ano"]).merge(d, on=["deputado_id", "ano"])
    f["r"] = pd.to_datetime(f.dt_reserva)
    f["p"] = pd.to_datetime(f.dt_deposito).fillna(pd.to_datetime(f.dt_primeiro_pagamento))
    f["d0"] = pd.to_datetime(f.ano.astype(str) + "-01-01")
    f["lv"], f["mun"] = np.log(f.valor_reservado), f.municipio_ibge.astype(str) + "_" + f.ano.astype(str)
    f["lote"] = f.ano.astype(str) + "_" + f.acao_cod.astype(str) + "_" + f.modalidade_cod.astype(str)
    return tempos(f)


def tempos(u):
    u["t_emp"], u["t_ep"] = (u.r - u.d0).dt.days, (u.p - u.r).dt.days
    u["empenhado"], u["pago"] = u.r.notna() * 1.0, u.p.notna() * 1.0
    u["semana"] = u.lote + "_" + u.r.dt.strftime("%G%V").fillna("")
    # sem censura: pago em até 60 dias do empenho, só para empenhos com 60 dias de observação
    u["em60"] = np.where(u.r.notna() & (u.r + pd.Timedelta(days=60) <= FIM), (u.t_ep <= 60) * 1.0, np.nan)
    u["grupo"] = u.partido.astype(str)
    return u


def reg(u, y, fe, x="voto10", grupo="grupo"):
    """MQO com efeitos fixos (tira a média de cada grupo) e erros agrupados. Devolve b, IC 95%, p, n, média."""
    v = list(dict.fromkeys([y, x, "lv", "lider", "pres_comissao"]))
    t = u.dropna(subset=v + fe + [grupo])
    t = t[np.logical_and.reduce([t.groupby(f)[f].transform("size") > 1 for f in fe])]
    R = t[v].astype(float)
    for _ in range(200):
        velho = R.to_numpy().copy()
        for f in fe:
            R = R - R.groupby(t[f].to_numpy()).transform("mean")
        if abs(R.to_numpy() - velho).max() < 1e-6:
            break
    Y, X = R[y].to_numpy(), R[v[1:]].to_numpy()
    XX = np.linalg.pinv(X.T @ X)
    b = XX @ X.T @ Y
    sc = pd.DataFrame(X * (Y - X @ b)[:, None]).groupby(t[grupo].to_numpy()).sum().to_numpy()
    g = len(sc)
    ep = (XX @ sc.T @ sc @ XX * g / (g - 1))[0, 0] ** .5
    q = stats.t.ppf(.975, g - 1)
    return b[0], b[0] - q * ep, b[0] + q * ep, 2 * stats.t.sf(abs(b[0] / ep), g - 1), len(t), t[y].mean()


def linha(nome, r, m=1, casas=1):
    return f"| {nome} | {br(r[5] * m, casas)} | {br(r[0] * m, 2)} | {br(r[1] * m, 2)} a {br(r[2] * m, 2)} | {br(r[3])} | {br(r[4], 0)} |"


CAB = ["| Medida | Média | +10 p.p. de voto com o governo | IC 95% | p | n |", "|---|---|---|---|---|---|"]


def tabelas(c, i):
    j = i[i.ano >= 2025]
    L = ["# Tabela 14. Tempo e execução: emendas de comissão e individuais da saúde, 2025 e 2026", "",
         "Voto do ano anterior. Controles: valor, líder, presidente de comissão. Erros agrupados por partido.", "",
         "## Comissão: pedidos da mesma emenda, mesma data e mesma ação", ""] + CAB
    L += [linha("Foi empenhado (%)", reg(c, "empenhado", ["lote"]), 100), linha("Foi pago (%)", reg(c, "pago", ["lote"]), 100),
          linha("Dias do pedido ao empenho", reg(c, "t_emp", ["lote"])), linha("Dias do empenho ao pagamento", reg(c, "t_ep", ["lote"])),
          linha("Idem, mesmo município", reg(c, "t_ep", ["lote", "mun"])), linha("Idem, mesma semana de empenho", reg(c, "t_ep", ["semana"])),
          linha("Idem, dentro do partido", reg(c, "t_ep", ["lote", "partido"], grupo="deputado_id")),
          linha("Pago em até 60 dias do empenho (%)", reg(c, "em60", ["lote"]), 100)]
    L += ["", "## Individual: mesmo ano, ação e modalidade", ""] + CAB
    L += [linha("Foi pago (%)", reg(j, "pago", ["lote"]), 100), linha("Dias de 1º de janeiro ao empenho", reg(j, "t_emp", ["lote"])),
          linha("Dias do empenho ao pagamento", reg(j, "t_ep", ["lote"])), linha("Idem, mesmo município", reg(j, "t_ep", ["lote", "mun"])),
          linha("Idem, mesma semana de empenho", reg(j, "t_ep", ["semana"])),
          linha("Idem, mesma semana e mesmo município", reg(j, "t_ep", ["semana", "mun"])),
          linha("Idem, dentro do partido", reg(j, "t_ep", ["lote", "partido"], grupo="deputado_id")),
          linha("Idem, sem o PL", reg(j[j.partido.ne("PL")], "t_ep", ["lote"])),
          linha("Pago em até 60 dias do empenho (%)", reg(j, "em60", ["lote"]), 100),
          linha("Idem, mesmo dia de empenho", reg(j.assign(dia=j.lote + j.r.astype(str)), "em60", ["dia"]), 100),
          linha("Idem, mesmo município", reg(j, "em60", ["lote", "mun"]), 100),
          linha("Idem, dentro do partido", reg(j, "em60", ["lote", "partido"], grupo="deputado_id"), 100)]
    for a in (2024, 2025, 2026):
        L.append(linha(f"Pago em até 60 dias do empenho (%), {a}", reg(i[i.ano == a], "em60", ["lote"]), 100))
    for a in (2024, 2025, 2026):
        L.append(linha(f"Dias do empenho ao pagamento, {a}", reg(i[i.ano == a], "t_ep", ["lote"])))
    (RESULTADOS / "tab14_quem_recebe_antes.md").write_text("\n".join(L) + "\n")
    def g(u):
        u = u[u.em60.notna()]
        return u.groupby("partido").agg(n=("em60", "size"), em60=("em60", "mean"), pago=("pago", "mean"))
    t = g(c).join(g(j), lsuffix="_c", rsuffix="_i").join(pd.concat([c, j]).drop_duplicates(["deputado_id", "ano"]).groupby("partido").apoio_gov.mean())
    t = t[(t.n_c >= 100) & (t.n_i >= 300)].sort_values("apoio_gov", ascending=False)
    L = ["# Tabela 15. Pago em até 60 dias do empenho, por partido, saúde, 2025 e 2026 (sem controles)", "",
         "Só empenhos com pelo menos 60 dias de observação.", "",
         "| Partido | Voto com o governo (%) | Comissão: em 60 dias (%) | já pago (%) | n | Individual: em 60 dias (%) | já pago (%) | n |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {p} | {br(100 * r.apoio_gov, 0)} | {br(100 * r.em60_c, 0)} | {br(100 * r.pago_c, 0)} | {br(r.n_c, 0)} | {br(100 * r.em60_i, 0)} | {br(100 * r.pago_i, 0)} | {br(r.n_i, 0)} |"
          for p, r in t.iterrows()]
    q = j[j.partido.isin(["PT", "PL"]) & j.em60.notna()].groupby(["ano", "partido"])[["em60", "pago"]].mean()
    L += ["", "Individual, PT e PL por ano:", "", "| Ano | Partido | Em 60 dias (%) | Já pago (%) |", "|---|---|---|---|"]
    L += [f"| {a} | {p} | {br(100 * r.em60, 0)} | {br(100 * r.pago, 0)} |" for (a, p), r in q.iterrows()]
    (RESULTADOS / "tab15_espera_por_partido.md").write_text("\n".join(L) + "\n")
    return t


def figura(t):
    t = t.sort_values("apoio_gov")
    fig, ax = plt.subplots(figsize=(8, 5.2), dpi=200)
    y = range(len(t))
    ax.hlines(y, 100 * t.em60_c, 100 * t.em60_i, color="#d9d9d9", lw=2, zorder=1)
    ax.scatter(100 * t.em60_i, y, s=70, color="#257de0", label="Individual", zorder=3, edgecolor="white")
    ax.scatter(100 * t.em60_c, y, s=70, color="#f47230", label="Comissão", zorder=3, edgecolor="white")
    ax.set_yticks(list(y), [f"{p} ({br(100 * v, 0)}%)" for p, v in t.apoio_gov.items()])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", lw=.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_xlim(0, 100)
    ax.set_xlabel("% pago em até 60 dias depois do empenho")
    ax.legend(ncol=2, frameon=False, loc="lower left", bbox_to_anchor=(-.01, 1.0))
    ax.set_title("Na emenda individual, a oposição espera mais; na de comissão, não", loc="left", weight="bold", fontsize=11.5, pad=28)
    fig.text(.01, .005, "Entre parênteses, voto com o governo. Emendas da saúde de 2025 e 2026. Fontes: Portal da Transparência e FNS.", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, .03, 1, 1))
    fig.savefig(RESULTADOS / "fig4_espera_por_partido.png")


if __name__ == "__main__":
    dep = deputados()
    com, ind = comissao(dep), individual(dep)
    figura(tabelas(com, ind))
    for n in ("tab14_quem_recebe_antes", "tab15_espera_por_partido"):
        print((RESULTADOS / f"{n}.md").read_text())
