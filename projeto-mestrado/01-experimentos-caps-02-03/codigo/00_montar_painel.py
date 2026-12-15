"""Monta as duas bases usadas em todos os experimentos.

1. Painel deputado × ano × governo (dados/painel_deputado_ano.parquet). Uma linha = um deputado federal
   num ano civil (e num governo, porque 2016 tem Dilma e Temer). Colunas principais:
   - apoio_gov: fração das votações nominais de Plenário (com orientação do governo) em que o deputado
     votou como o governo orientou. Vai de 0 a 1.
   - apoio_div: a mesma fração, só nas votações em que o partido e o governo orientaram em sentidos opostos.
   - na_base: fração das votações em que o partido do deputado tinha ministério (gabinetes do Ipea).
   - lider: 1 se o deputado foi Líder de partido, bloco ou federação em algum momento do ano.
   - pres_comissao: 1 se presidiu alguma comissão permanente no ano.
   - autorizado_mi, emendas_mi, pago_mi: autorizado, empenhado e pago das emendas individuais (RP-6) do
     exercício, em R$ milhões correntes (SIGA Brasil, gold `emendas/dim_emenda`).
   - apoios_rp8, apoios_rp9: em quantas emendas de comissão e de relator o deputado aparece como apoiador.
   - rp8_saude_mi: quanto o deputado PEDIU de emendas de comissão da saúde (2025 e 2026, FNS).
   - dia_metade, frac_ate_jun, frac_no_ano, frac_ff, frac_pix: o calendário do pagamento da cota do
     exercício (ver pagamentos_por_dia abaixo).

2. Pagamentos por deputado e por dia (dados/pagamentos_rp6_dia.parquet), o "P2" do desenho 6-c.1: quanto
   das emendas individuais de cada deputado foi pago em cada dia, separado pelo caminho do dinheiro
   (fundo a fundo, Pix, convênio...). Vem do gold `emendas/fato_parte`, que tem a data de cada pagamento.

O autor da emenda é um código de 4 dígitos. A ligação com o deputado vem pronta do gold
(`emendas/ponte_autor_ano`, autor × exercício → deputado da legislatura em que a emenda foi apresentada).
"""
import numpy as np
import pandas as pd

import comum
from comum import br, pct

comum.usar_chamber()
from analises.comum import config, p1  # noqa: E402

LEGS = (53, 54, 55, 56, 57)
LEG_DO_ANO = {a: 53 + (a - 2007) // 4 for a in range(2007, 2027)}


# ---------------------------------------------------------------- 1. votações (P1)
def votos_por_deputado_ano():
    partes = []
    for leg in LEGS:
        v = p1.carregar_cache(leg)
        v = v[v["fonte_orient_gov"].isin(comum.ORIENTACAO_PRINCIPAL) & v["seguiu_gov"].notna()].copy()
        v["ano"] = pd.to_datetime(v["data"]).dt.year
        v["seguiu_gov"] = v["seguiu_gov"].astype(float)
        v["seguiu_div"] = np.where(v["divergente"], v["seguiu_gov"], np.nan)
        partes.append(v[["deputado_id", "ano", "governo", "partido", "deputado_siglaUf",
                         "seguiu_gov", "seguiu_div", "na_base", "idVotacao"]])
    v = pd.concat(partes, ignore_index=True)
    g = v.groupby(["deputado_id", "ano", "governo"])
    d = g.agg(n_votos=("seguiu_gov", "size"), apoio_gov=("seguiu_gov", "mean"),
              n_div=("seguiu_div", "count"), apoio_div=("seguiu_div", "mean"),
              na_base=("na_base", "mean"),
              partido=("partido", lambda s: s.mode().iloc[0]),
              uf=("deputado_siglaUf", lambda s: s.mode().iloc[0])).reset_index()
    return d, v


# ---------------------------------------------------------------- 2. cargos (líder, comissão)
def cargos():
    lid, com = [], []
    fora = {"Governo na CD", "Maioria na CD", "Minoria na CD", "Oposição na CD"}
    for leg in LEGS:
        lp = pd.read_parquet(comum.CHAMBER / f"dados/leg{leg}/lideres.parquet")
        lp = lp[lp["titulo"].eq("Líder") & ~lp["bancada_nome"].isin(fora)]
        for _, r in lp.iterrows():
            ini = pd.to_datetime(r["dataInicio"]).year
            fim = pd.to_datetime(r["dataFim"]).year if pd.notna(r["dataFim"]) else config.LEGISLATURAS[leg][1].year
            lid += [(str(r["deputado_id"]), a) for a in range(ini, fim + 1)]
        o = pd.read_parquet(comum.CHAMBER / f"dados/leg{leg}/deputados_orgaos.parquet")
        o = o[o["titulo"].eq("Presidente") & o["tipoOrgao"].astype(str).str.contains("Permanente", na=False)]
        for _, r in o.iterrows():
            ini = pd.to_datetime(r["dataInicio"]).year
            fim = pd.to_datetime(r["dataFim"]).year if pd.notna(r["dataFim"]) else config.LEGISLATURAS[leg][1].year
            com += [(str(r["id"]), a) for a in range(ini, fim + 1)]
    lid = pd.DataFrame(lid, columns=["deputado_id", "ano"]).drop_duplicates().assign(lider=1)
    com = pd.DataFrame(com, columns=["deputado_id", "ano"]).drop_duplicates().assign(pres_comissao=1)
    return lid, com


# ---------------------------------------------------------------- 3. emendas (gold)
def emendas_por_deputado():
    """Deputado × exercício: autorizado, empenhado e pago das emendas RP-6 (SIGA, via gold)."""
    e = comum.gold("emendas/dim_emenda")
    p = comum.gold("emendas/ponte_autor_ano")[["autor_cod", "ano", "deputado_id"]].dropna()
    ind = e[e["rp"].eq(6)].merge(p, on=["autor_cod", "ano"], how="left")
    taxa = ind.loc[ind["deputado_id"].notna(), "valor_empenhado"].sum() / ind["valor_empenhado"].sum()
    print(f"Empenhado RP-6 (SIGA) ligado a um deputado federal: {comum.pct(taxa)} "
          "(o resto é de senadores)")
    g = (ind.dropna(subset=["deputado_id"]).groupby(["deputado_id", "ano"])
         [["valor_autorizado", "valor_empenhado", "valor_pago"]].sum() / 1e6)
    g.columns = ["autorizado_mi", "emendas_mi", "pago_mi"]
    return g.reset_index(), e


def pagamentos_por_dia():
    """P2: deputado × exercício × dia × caminho do dinheiro, só emendas individuais (RP-6) pagas.

    Data do pagamento: `dt_primeiro_pagamento` da parte (ordem bancária do Portal, TransfereGov ou 1º
    desembolso do convênio); na saúde fundo a fundo, a data do depósito do FNS (`dt_deposito`). Uma parte
    paga em várias vezes entra inteira na data do primeiro pagamento (é o caso de 7% do valor)."""
    f = comum.gold("emendas/fato_parte")
    f = f[f["rp"].eq(6) & (f["valor_pago"] > 0)].copy()
    f["dt"] = pd.to_datetime(f["dt_primeiro_pagamento"].fillna(f["dt_deposito"]))
    f["fonte_data"] = np.where(f["dt_primeiro_pagamento"].notna(), f["fonte_dt_pagamento"],
                               np.where(f["dt_deposito"].notna(), "fns_deposito", "sem data"))
    total = f["valor_pago"].sum()
    print(f"Pago RP-6 nas partes do gold: R$ {br(total / 1e9, 1)} bi; de onde vem a data do pagamento:")
    print((f.groupby("fonte_data")["valor_pago"].sum() / total).sort_values(ascending=False)
          .map(lambda x: pct(x)).to_string())
    p = comum.gold("emendas/ponte_autor_ano")[["autor_cod", "ano", "deputado_id"]].dropna()
    f = f.merge(p, on=["autor_cod", "ano"], how="left")
    print(f"Ligado a um deputado federal: {pct(f.loc[f['deputado_id'].notna(), 'valor_pago'].sum() / total)} "
          "(o resto é de senadores)")
    f = f.dropna(subset=["deputado_id", "dt"])
    f["caminho"] = f["como_viaja"].where(f["como_viaja"].isin(["fundo_a_fundo", "pix"]), "outros")
    p2 = (f.groupby(["deputado_id", "ano", "dt", "caminho"])["valor_pago"].sum() / 1e6).rename("pago_mi")
    p2 = p2.reset_index().rename(columns={"ano": "exercicio"})
    p2["deputado_id"] = p2["deputado_id"].astype(str)
    p2["exercicio"] = p2["exercicio"].astype(int)
    return p2


def calendario_por_deputado(p2):
    """Deputado × exercício: em que ritmo a cota do ano foi paga.

    - dia_metade: dias entre 1º de janeiro do exercício e o dia em que o deputado completou metade do que
      recebeu nos 24 meses seguintes (horizonte fixo, para comparar anos).
    - pago_ate_jun_mi / pago_no_ano_mi: pago até 30 de junho e até 31 de dezembro do próprio exercício.
    - frac_ff, frac_pix: parte do pago que foi fundo a fundo (saúde) e por transferência especial (Pix).
      O caminho é escolhido pelo deputado ao indicar a emenda, e cada caminho tem o seu ritmo."""
    q = p2.copy()
    q["dias"] = (q["dt"] - pd.to_datetime(pd.DataFrame({"year": q["exercicio"], "month": 1, "day": 1}))).dt.days
    q = q[q["dias"] >= 0]
    h = q[q["dias"] < 731].sort_values("dias")
    h["acum"] = h.groupby(["deputado_id", "exercicio"])["pago_mi"].cumsum()
    h["total"] = h.groupby(["deputado_id", "exercicio"])["pago_mi"].transform("sum")
    metade = h[h["acum"] >= h["total"] / 2].groupby(["deputado_id", "exercicio"])["dias"].min().rename("dia_metade")
    g = q.groupby(["deputado_id", "exercicio"])
    c = pd.DataFrame({
        "pago_ate_jun_mi": q[q["dias"] < 181].groupby(["deputado_id", "exercicio"])["pago_mi"].sum(),
        "pago_no_ano_mi": q[q["dias"] < 365].groupby(["deputado_id", "exercicio"])["pago_mi"].sum(),
        "pago_datado_mi": g["pago_mi"].sum(),
        "frac_ff": q[q["caminho"].eq("fundo_a_fundo")].groupby(["deputado_id", "exercicio"])["pago_mi"].sum(),
        "frac_pix": q[q["caminho"].eq("pix")].groupby(["deputado_id", "exercicio"])["pago_mi"].sum(),
    }).fillna(0.0)
    c["frac_ff"] /= c["pago_datado_mi"]
    c["frac_pix"] /= c["pago_datado_mi"]
    c = c.join(metade).reset_index().rename(columns={"exercicio": "ano"})
    return c.drop(columns="pago_datado_mi")


def rp8_saude_por_deputado():
    """Quanto cada deputado pediu de emendas de comissão (RP-8) da saúde, 2025 e 2026 (FNS, gold
    `emendas/ponte_emenda_solicitante_saude`). É o valor do PEDIDO (adições menos reduções), não autoria
    nem garantia de pagamento."""
    s = comum.gold("emendas/ponte_emenda_solicitante_saude")
    s = s[s["casa"].eq("camara") & s["parlamentar_id"].notna()]
    r = (s.groupby(["parlamentar_id", "ano"])["valor_pedido"].sum() / 1e6).rename("rp8_saude_mi").reset_index()
    return r.rename(columns={"parlamentar_id": "deputado_id"}), sorted(s["ano"].unique())


def apoios_por_deputado():
    a = comum.gold("emendas/ponte_emenda_apoiador")
    a = a[a["casa"].eq("camara") & a["parlamentar_id"].notna()]
    n = a.groupby(["parlamentar_id", "ano_emenda", "rp"])["codigo_emenda"].nunique().unstack("rp", fill_value=0)
    n = n.rename(columns={8: "apoios_rp8", 9: "apoios_rp9"}).reset_index()
    return n.rename(columns={"parlamentar_id": "deputado_id", "ano_emenda": "ano"})


def main():
    comum.titulo("Montando o painel deputado × ano")
    d, _ = votos_por_deputado_ano()
    print(f"Votações: {len(d)} linhas deputado × ano × governo, {d['deputado_id'].nunique()} deputados")

    lid, com = cargos()
    d = d.merge(lid, on=["deputado_id", "ano"], how="left").merge(com, on=["deputado_id", "ano"], how="left")
    d[["lider", "pres_comissao"]] = d[["lider", "pres_comissao"]].fillna(0).astype(int)

    em, e = emendas_por_deputado()
    em["deputado_id"] = em["deputado_id"].astype(str)
    d = d.merge(em, on=["deputado_id", "ano"], how="left")
    ap = apoios_por_deputado()
    ap["deputado_id"] = ap["deputado_id"].astype(str)
    d = d.merge(ap, on=["deputado_id", "ano"], how="left")

    p2 = pagamentos_por_dia()
    p2.to_parquet(comum.PAGAMENTOS, index=False)
    print(f"Pagamentos por dia gravados em {comum.PAGAMENTOS.relative_to(comum.PASTA)}: {len(p2)} linhas, "
          f"{p2['deputado_id'].nunique()} deputados, de {p2['dt'].min():%d/%m/%Y} a {p2['dt'].max():%d/%m/%Y}")
    cal = calendario_por_deputado(p2)
    d = d.merge(cal, on=["deputado_id", "ano"], how="left")
    r8, anos_r8 = rp8_saude_por_deputado()
    r8["deputado_id"] = r8["deputado_id"].astype(str)
    d = d.merge(r8, on=["deputado_id", "ano"], how="left")
    d.loc[d["ano"].isin(anos_r8), "rp8_saude_mi"] = d.loc[d["ano"].isin(anos_r8), "rp8_saude_mi"].fillna(0.0)

    tem_emendas = d["ano"] >= comum.ANO_EC86
    for c in ("autorizado_mi", "emendas_mi", "pago_mi", "pago_ate_jun_mi", "pago_no_ano_mi"):
        d.loc[tem_emendas, c] = d.loc[tem_emendas, c].fillna(0.0)
    d["exec_emp"] = np.where(d["autorizado_mi"] > 0, d["emendas_mi"] / d["autorizado_mi"], np.nan)
    for c in ("ate_jun", "no_ano"):
        d[f"frac_{c}"] = np.where(d["autorizado_mi"] > 0, d[f"pago_{c}_mi"] / d["autorizado_mi"], np.nan)
    for c, (ini, fim) in {"apoios_rp9": comum.ANOS_RP9, "apoios_rp8": (2023, 2026)}.items():
        if c not in d:
            d[c] = np.nan
        dentro = d["ano"].between(ini, fim)
        d.loc[dentro, c] = d.loc[dentro, c].fillna(0)
        d.loc[~dentro, c] = np.nan

    d.to_parquet(comum.PAINEL, index=False)
    # série anual por RP (SIGA, todas as emendas, inclusive senadores, bancadas, comissões e relator)
    serie = (e[e["ano"].between(2015, 2026)].groupby(["ano", "rp"])
             [["valor_autorizado", "valor_empenhado", "valor_pago"]].sum() / 1e9).reset_index()
    serie.to_csv(comum.DADOS / "siga_por_rp_ano.csv", index=False)
    print(f"Painel gravado em {comum.PAINEL.relative_to(comum.PASTA)}: {len(d)} linhas")
    print(d.describe().T[["count", "mean", "min", "max"]].round(3).to_string())


if __name__ == "__main__":
    main()
