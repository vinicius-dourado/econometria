"""Passo 12: perder a cadeira faz a emenda do deputado ir para o fim da fila?

A emenda do ano seguinte à eleição foi escrita pelo deputado da legislatura que acabou, e a lei manda pagar do mesmo jeito.
Quem perdeu a reeleição continua autor, mas deixou de ter voto na Câmara. Comparamos quem ganhou e quem perdeu, antes e
depois, e olhamos com mais cuidado os que ficaram perto da última vaga da lista."""
import importlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comum import RESULTADOS, br

p11 = importlib.import_module("11_entrar_e_sair_do_governo")
p10 = p11.p10
TSE = p11.CHAMBER / "dados" / "tse"
BLOCO_PT = ["PT", "PC do B", "PCDOB", "PV"]


def candidatos():
    """Candidatos a deputado federal com a distância até a última vaga da lista, em % da linha de corte."""
    g = pd.read_parquet(TSE / "candidatos_gerais.parquet")
    g = g[g.DS_CARGO.eq("DEPUTADO FEDERAL")].assign(ano_el=lambda x: x.ANO_ELEICAO.astype(int))
    g = g[["ano_el", "SQ_CANDIDATO", "DS_COMPOSICAO_COLIGACAO", "SG_FEDERACAO"]].drop_duplicates(["ano_el", "SQ_CANDIDATO"])
    t = pd.read_parquet(TSE / "depfed_resumo.parquet").assign(ano_el=lambda x: x.ANO_ELEICAO.astype(int))
    t = t[t.ano_el.isin([2014, 2018, 2022, 2026])].merge(g, on=["ano_el", "SQ_CANDIDATO"], how="left")
    col = t.DS_COMPOSICAO_COLIGACAO.astype(object)
    fed = t.SG_FEDERACAO.astype(object).where(~t.SG_FEDERACAO.fillna("#").astype(str).str.startswith("#"))
    lista = col.where(col.fillna("").astype(str).str.contains("/"), fed.fillna(t.SG_PARTIDO.astype(object)))
    t["lista"] = t.ano_el.astype(str) + "_" + t.SG_UF.astype(str) + "_" + lista.astype(str)
    sit = t.DS_SIT_TOT_TURNO.fillna("").astype(str)
    t["ganhou"] = sit.str.startswith("ELEITO")
    t = t[t.ganhou | sit.eq("SUPLENTE")]
    ult, pri = t[t.ganhou].groupby("lista").votos_total.min(), t[~t.ganhou].groupby("lista").votos_total.max()
    corte = (t.lista.map(ult) + t.lista.map(pri)) / 2
    t["margem"] = 100 * (t.votos_total - corte) / corte
    ids = pd.concat([pd.read_parquet(p11.CHAMBER / f"dados/leg{k}/deputados_complemento.parquet")[["id", "cpf_hash"]] for k in (54, 55, 56, 57)])
    t = t.merge(ids.drop_duplicates("id"), on="cpf_hash").assign(deputado_id=lambda x: x.id.astype(str))
    return t[["ano_el", "deputado_id", "SG_PARTIDO", "lista", "ganhou", "margem"]].dropna(subset=["margem"]).drop_duplicates(["ano_el", "deputado_id"])


def painel(f, c, eleicao, inicio):
    f = f.copy()
    for y in ("em60", "dias"):
        f[y + "_r"] = f[y] - f.groupby("lote")[y].transform("mean")
    a = f[f.ano.between(inicio, eleicao + 1)].groupby(["deputado_id", "ano"]).agg(
        fila=("fila", "mean"), em60_r=("em60_r", "mean"), dias_r=("dias_r", "mean"), em60=("em60", "mean")).reset_index()
    a = a.merge(c[c.ano_el.eq(eleicao)], on="deputado_id")
    a = a[a.groupby("deputado_id").ano.transform("max").eq(eleicao + 1)].copy()
    a["perdeu"] = (~a.ganhou) * 1.0
    a["d"] = a.perdeu * a.ano.eq(eleicao + 1)
    a["part_ano"], a["ano_s"] = a.SG_PARTIDO.astype(str) + "_" + a.ano.astype(str), a.ano.astype(str)
    a["lv"], a["lider"], a["pres_comissao"] = 0.0, 0.0, 0.0
    return a


def did(a, y="fila", fe=("deputado_id", "ano_s"), x="d"):
    return p10.reg(a, y, list(fe), x=x, grupo="deputado_id")


def sorteio(z, h, y="fila", n=5000):
    s = z[z.margem.abs() < h].dropna(subset=[y])
    v, t = s[y].to_numpy(), s.perdeu.to_numpy()
    b = v[t == 1].mean() - v[t == 0].mean()
    rng = np.random.default_rng(2026)
    k = sum(abs(v[q == 1].mean() - v[q == 0].mean()) >= abs(b) for q in (rng.permutation(t) for _ in range(n)))
    return b, (k + 1) / (n + 1), int(t.sum()), int((1 - t).sum())


def rd(z, y="fila"):
    from rdrobust import rdrobust
    s = z.dropna(subset=[y])
    s = s[s.margem.abs() < 150]
    o = rdrobust(s[y], -s.margem, masspoints="off")       # sinal trocado: à direita do corte está quem perdeu
    return o.coef.iloc[0, 0], o.ci.iloc[2, 0], o.ci.iloc[2, 1], o.pv.iloc[2, 0], o.bws.iloc[0, 0], int(sum(o.N_h))


def main():
    f, c = p11.base(), candidatos()
    P = {2022: painel(f, c, 2022, 2020), 2018: painel(f, c, 2018, 2016)}
    L = ["# Tabela 19. Perder a reeleição e a posição na fila (emendas individuais da saúde)", "",
         "0 = primeiro a receber, 100 = último, entre empenhos do mesmo mês, ação e modalidade. Positivo = perdeu a cadeira e passou a esperar mais.",
         "Diferença em diferenças com efeito fixo de deputado e de ano, erros agrupados por deputado.", "",
         "| Eleição | Comparação | Efeito na fila | IC 95% | p | Pago em até 60 dias (p.p.) | p | Dias | p | Deputados (perderam) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for e, a in P.items():
        casos = [("Todos", a, ("deputado_id", "ano_s")), ("Mesmo partido e ano", a, ("deputado_id", "part_ano")),
                 ("A até 30% da última vaga", a[a.margem.abs() < 30], ("deputado_id", "ano_s")),
                 ("A até 15% da última vaga", a[a.margem.abs() < 15], ("deputado_id", "ano_s"))]
        if e == 2022:
            casos += [("PT, PCdoB e PV", a[a.SG_PARTIDO.isin(BLOCO_PT)], ("deputado_id", "ano_s")),
                      ("PL", a[a.SG_PARTIDO.eq("PL")], ("deputado_id", "ano_s")),
                      ("Demais partidos", a[~a.SG_PARTIDO.isin(BLOCO_PT + ["PL"])], ("deputado_id", "ano_s"))]
        for nome, s, fe in casos:
            r, m, d = did(s, "fila", fe), did(s, "em60_r", fe), did(s, "dias_r", fe)
            L.append(f"| {e} | {nome} | {br(r[0], 1)} | {br(r[1], 1)} a {br(r[2], 1)} | {br(r[3])} | {br(100 * m[0], 1)} | {br(m[3])} | "
                     f"{br(d[0], 1)} | {br(d[3])} | {s.deputado_id.nunique()} ({s[s.perdeu == 1].deputado_id.nunique()}) |")
    L += ["", "## Antes da eleição eles andavam juntos? Diferença de quem perdeu em relação ao ano da eleição", "",
          "| Eleição | Ano | Diferença | IC 95% | p |", "|---|---|---|---|---|"]
    for e, a in P.items():
        for k in sorted(set(a.ano) - {e}):
            s = a[a.ano.isin([k, e])].assign(x=lambda t: t.perdeu * t.ano.eq(k))
            r = did(s, x="x")
            L.append(f"| {e} | {k}{' (depois)' if k > e else ''} | {br(r[0], 1)} | {br(r[1], 1)} a {br(r[2], 1)} | {br(r[3])} |")
    L += ["", "## Perto da última vaga, só o ano seguinte à eleição", "", "Diferença simples entre quem perdeu e quem ganhou, com p por sorteio.", "",
          "| Eleição | Distância da última vaga | Diferença na fila | p | Perderam | Ganharam | Mesma conta antes da eleição | p |", "|---|---|---|---|---|---|---|---|"]
    for e, a in P.items():
        for h in (5, 10, 15, 20, 30):
            r, q = sorteio(a[a.ano == e + 1], h), sorteio(a[a.ano == e], h)
            L.append(f"| {e} | até {h}% | {br(r[0], 1)} | {br(r[1])} | {r[2]} | {r[3]} | {br(q[0], 1)} | {br(q[1])} |")
    L += ["", "## Regressão descontínua clássica (reta de cada lado, rdrobust)", "",
          "| Eleição | Salto na vaga | IC 95% robusto | p | Janela | n |", "|---|---|---|---|---|---|"]
    for e, a in P.items():
        r = rd(a[a.ano == e + 1])
        L.append(f"| {e} | {br(r[0], 1)} | {br(r[1], 1)} a {br(r[2], 1)} | {br(r[3])} | {br(r[4], 0)}% | {r[5]} |")
    au = set(f[f.ano == 2026].deputado_id)
    x = c[c.ano_el.eq(2026) & c.deputado_id.isin(au)]
    L += ["", "## Para 2027 (ainda não observado)", "", f"Autores de emenda de 2026 que concorreram à reeleição em 2026: {len(x)}; perderam {int((~x.ganhou).sum())}. "
          f"A até 15% da última vaga: {int((x.margem.abs() < 15).sum())} ({int(((x.margem.abs() < 15) & ~x.ganhou).sum())} perderam)."]
    (RESULTADOS / "tab19_perder_a_cadeira.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    figura(P[2022])


def figura(a):
    fig, (e, d) = plt.subplots(1, 2, figsize=(10, 4.6), dpi=200, gridspec_kw={"wspace": .28})
    m = a.groupby(["ano", "perdeu"]).fila.mean().unstack()
    for k, cor, nome in ((0.0, "#257de0", "Reeleitos"), (1.0, "#f47230", "Derrotados")):
        e.plot(m.index, m[k], color=cor, lw=2.2, marker="o", ms=7, mec="white")
        e.text(2023.1, m[k].iloc[-1], nome, va="center", fontsize=9.5)
    e.axvline(2022.5, color="#191919", lw=1, ls=(0, (4, 3)))
    e.set_xticks(sorted(m.index))
    e.set_xlim(2019.8, 2023.9)
    e.set_title("Antes e depois da eleição de 2022", loc="left", fontsize=10.5, weight="bold")
    z = a[(a.ano == 2023) & (a.margem.abs() < 60)]
    for s, cor in ((z[z.perdeu == 0], "#257de0"), (z[z.perdeu == 1], "#f47230")):
        b = s.groupby(pd.cut(s.margem, np.arange(-60, 61, 10))).agg(x=("margem", "mean"), y=("fila", "mean"), n=("fila", "size")).query("n >= 5")
        d.scatter(s.margem, s.fila, s=9, color=cor, alpha=.22, lw=0)
        d.scatter(b.x, b.y, s=60, color=cor, edgecolor="white", zorder=3)
    d.axvline(0, color="#191919", lw=1, ls=(0, (4, 3)))
    d.set_xlabel("Distância até a última vaga da lista (%)")
    d.set_title("Em 2023, perto da última vaga", loc="left", fontsize=10.5, weight="bold")
    for ax, lim in ((e, (65, 35)), (d, (100, 0))):
        ax.set_ylim(*lim)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", lw=.7)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.set_ylabel("Posição na fila (mais alto = recebe antes)")
    fig.text(.01, .005, "Emendas individuais da saúde. À direita, pontos grandes são médias por faixa de 10%, com 5 deputados ou mais.", fontsize=7.5, color="#555")
    fig.subplots_adjust(left=.07, right=.98, top=.9, bottom=.17)
    fig.savefig(RESULTADOS / "fig6_perder_a_cadeira.png")


if __name__ == "__main__":
    main()
