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
import re
import unicodedata

import duckdb
import numpy as np
import pandas as pd

import comum

comum.usar_chamber()
from analises.comum import config, p1  # noqa: E402

LEGS = (53, 54, 55, 56, 57)
LEG_DO_ANO = {a: 53 + (a - 2007) // 4 for a in range(2007, 2027)}
# A emenda executada no ano t foi apresentada no ano t-1, ao orçamento de t. Por isso o autor é
# procurado na legislatura de t-1: em 2019, as emendas pagas são de quem era deputado em 2018.
LEG_DO_AUTOR = {a: LEG_DO_ANO[a - 1] for a in range(2008, 2027)}


def txt(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z ]", "", s.upper()).strip()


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


# ---------------------------------------------------------------- 3. emendas (empenhos)
def empenhos():
    pasta = comum.CHAMBER / "dados/emendas/bronze/portal_transparencia_detalhe_empenho"
    con = duckdb.connect()
    con.sql("""create macro valor_br(x) as cast(replace(replace(replace(x, ' ', ''), '.', ''), ',', '.') as double)""")
    e = con.sql(f"""
        select autor, cast(substr(data_documento, 7, 4) as int) ano, valor_br(valor) valor, codigo_documento
        from read_parquet('{pasta.as_posix()}/*/*.parquet', hive_partitioning=0)
        where fase = 'Empenho'""").df()
    e = e.drop_duplicates("codigo_documento")   # a mesma NE aparece em mais de um ano de extração
    e["autor_cod"] = e["autor"].str.extract(r"^(\d{4})", expand=False)
    e["autor_nome"] = e["autor"].str.extract(r"^\d{4} - (.*)$", expand=False)
    cod = pd.to_numeric(e["autor_cod"], errors="coerce")
    e["tipo"] = np.select(
        [cod.between(1000, 4999) | cod.between(9000, 9999), cod.between(7100, 7199),
         cod.between(5000, 6999), cod.between(8100, 8199)],
        ["individual", "bancada", "comissao", "relator"], default="sem_autor")
    return e


def ligar_autores(e):
    """autor_cod × legislatura -> deputado_id, por nome normalizado (só casamentos únicos)."""
    autores = (e[e["tipo"].eq("individual")][["autor_cod", "autor_nome", "ano"]]
               .assign(leg=lambda d: d["ano"].map(LEG_DO_AUTOR)).dropna(subset=["leg"])
               .drop_duplicates(["autor_cod", "autor_nome", "leg"]))
    autores["nome_txt"] = autores["autor_nome"].map(txt)
    deps = []
    for leg in LEGS:
        d = pd.read_parquet(comum.CHAMBER / f"dados/leg{leg}/deputados.parquet")
        for col in ("nome", "nomeCivil"):
            deps.append(pd.DataFrame({"leg": leg, "deputado_id": d["id"].astype(str), "nome_txt": d[col].map(txt)}))
    deps = pd.concat(deps).drop_duplicates()
    m = autores.merge(deps, on=["leg", "nome_txt"], how="inner")
    m = m.groupby(["autor_cod", "leg"])["deputado_id"].agg(lambda s: s.unique().tolist()).reset_index()
    m = m[m["deputado_id"].map(len).eq(1)].assign(deputado_id=lambda d: d["deputado_id"].str[0])
    return m[["autor_cod", "leg", "deputado_id"]]


def main():
    comum.titulo("Montando o painel deputado × ano")
    d, _ = votos_por_deputado_ano()
    print(f"Votações: {len(d)} linhas deputado × ano × governo, {d['deputado_id'].nunique()} deputados")

    lid, com = cargos()
    d = d.merge(lid, on=["deputado_id", "ano"], how="left").merge(com, on=["deputado_id", "ano"], how="left")
    d[["lider", "pres_comissao"]] = d[["lider", "pres_comissao"]].fillna(0).astype(int)

    e = empenhos()
    lig = ligar_autores(e)
    ind = e[e["tipo"].eq("individual")].assign(leg=lambda x: x["ano"].map(LEG_DO_AUTOR))
    ind = ind.merge(lig, on=["autor_cod", "leg"], how="left")
    taxa = ind.loc[ind["deputado_id"].notna(), "valor"].sum() / ind["valor"].sum()
    print(f"Empenhos de emendas individuais ligados a um deputado: {comum.pct(taxa)} do valor "
          "(o resto é sobretudo de senadores, que não estão na Câmara, e de nomes ambíguos)")
    por_dep = (ind.dropna(subset=["deputado_id"]).groupby(["deputado_id", "ano"])["valor"].sum() / 1e6).rename("emendas_mi")
    d = d.merge(por_dep.reset_index(), on=["deputado_id", "ano"], how="left")
    tem_emendas = d["ano"] >= comum.ANO_EC86
    d.loc[tem_emendas, "emendas_mi"] = d.loc[tem_emendas, "emendas_mi"].fillna(0.0)
    # autor_ligado: o deputado tem ao menos um código de autor ligado (só faz sentido de 2015 em diante)
    d["autor_ligado"] = np.where(tem_emendas, d["deputado_id"].isin(set(lig["deputado_id"])), np.nan)

    d.to_parquet(comum.PAINEL, index=False)
    # série anual por tipo de emenda (para o experimento 4)
    serie = e[e["ano"].between(2015, 2026)].groupby(["ano", "tipo"])["valor"].sum().unstack(fill_value=0) / 1e9
    serie.to_csv(comum.DADOS / "empenhos_por_tipo_ano.csv")
    print(f"Painel gravado em {comum.PAINEL.relative_to(comum.PASTA)}: {len(d)} linhas")
    print(d.describe().T[["count", "mean", "min", "max"]].round(3).to_string())


if __name__ == "__main__":
    main()
