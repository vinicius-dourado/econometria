"""Monta o painel deputado × ano × governo usado em todos os experimentos.

Uma linha = um deputado federal num ano civil (e num governo, porque 2016 tem Dilma e Temer).

Colunas principais:
- apoio_gov: fração das votações nominais de Plenário (com orientação do governo) em que o deputado
  votou como o governo orientou. Vai de 0 a 1.
- apoio_div: a mesma fração, só nas votações em que o partido e o governo orientaram em sentidos opostos.
- na_base: fração das votações em que o partido do deputado tinha ministério (gabinetes do Ipea).
- lider: 1 se o deputado foi Líder de partido, bloco ou federação em algum momento do ano.
- pres_comissao: 1 se presidiu alguma comissão permanente no ano.
- emendas_mi: soma dos empenhos das emendas individuais do deputado com data no ano (R$ milhões
  correntes). Só existe de 2015 em diante, e só para os deputados ligados pelo nome (ver abaixo).

Os empenhos vêm de `dados/emendas/bronze/portal_transparencia_detalhe_empenho` (Portal da
Transparência). O autor da emenda é um código de 4 dígitos com nome ("2732 - ANDRE MOURA"). A
ligação com o deputado é pelo nome normalizado, comparado com o nome parlamentar e o nome civil dos
deputados da legislatura em que a emenda foi apresentada (a do ano anterior ao empenho); nomes que casam com mais de um deputado ficam de fora.
"""
import numpy as np
import pandas as pd

import comum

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

    tem_emendas = d["ano"] >= comum.ANO_EC86
    for c in ("autorizado_mi", "emendas_mi", "pago_mi"):
        d.loc[tem_emendas, c] = d.loc[tem_emendas, c].fillna(0.0)
    d["exec_emp"] = np.where(d["autorizado_mi"] > 0, d["emendas_mi"] / d["autorizado_mi"], np.nan)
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
