"""Passo 3: liga cada emenda ao deputado, ao partido e aos votos, e monta as duas bases do artigo.

Base do 1º estágio: uma linha por emenda (dados/estagio1.parquet).
Base do 2º estágio: uma linha por deputado e ano (insumos/painel_deputado_ano.csv).
Precisa do chamberofdeputiesBrazil clonado ao lado deste repositório (ou em CHAMBER_DIR).
"""
import difflib

import numpy as np
import pandas as pd

from comum import CHAMBER, DADOS, ESQUERDA, ESQUERDA_ESTRITA, INSUMOS, legislatura, nome_limpo, sigla

# ------------------------------------------------------------------ votos por deputado e ano, 2001-2020
a1 = pd.read_csv(INSUMOS / "apoio_deputado_ano_2001_2006.csv", dtype={"deputado_id": str})
f07 = INSUMOS / "apoio_deputado_ano_2007_2020.csv"
if not f07.exists():
    import sys
    sys.path.insert(0, str(CHAMBER))
    from analises.comum import p1
    blocos = []
    for leg in (53, 54, 55, 56):
        v = p1.carregar_cache(leg)
        v["ano"] = pd.to_datetime(v["data"]).dt.year
        # orientação oficial ou da bancada do governo (fontes 1 e 2), como na pasta 04
        v["ok"] = v.seguiu_gov.notna() & v.fonte_orient_gov.isin(["1_oficial", "2_bancada_governo"])
        v["sg"] = v.seguiu_gov.where(v.ok).fillna(0)
        nomes = pd.read_parquet(CHAMBER / f"dados/leg{leg}/deputados.parquet", columns=["id", "nome"])
        g = v.groupby(["ano", "deputado_id"]).agg(uf=("deputado_siglaUf", "last"), partido=("partido", lambda s: s.mode().iloc[0]),
                                                  n_votos=("ok", "sum"), n_com_governo=("sg", "sum")).reset_index()
        blocos.append(g.merge(nomes.assign(deputado_id=nomes.id.astype(str))[["deputado_id", "nome"]], on="deputado_id", how="left"))
    x = pd.concat(blocos)
    x = x[x.ano <= 2020].groupby(["ano", "deputado_id"], as_index=False).agg(
        nome=("nome", "last"), uf=("uf", "last"), partido=("partido", "last"), n_votos=("n_votos", "sum"), n_com_governo=("n_com_governo", "sum"))
    x["n_com_governo"] = x.n_com_governo.astype(int)
    x.to_csv(f07, index=False)
votos = pd.concat([a1, pd.read_csv(f07, dtype={"deputado_id": str})], ignore_index=True)
votos["partido"] = votos.partido.map(sigla)
votos["n"] = votos.nome.map(nome_limpo)

# ------------------------------------------------------------------ autor da emenda -> deputado
d = pd.read_parquet(DADOS / "emendas_2002_2020.parquet")
d["deputado"] = d.individual & ~(d.COD_TIPO_AUTOR.eq("02") | d.COD_AUTOR.str[0].eq("2") & d.COD_TIPO_AUTOR.isna())
aut = d[d.deputado].groupby(["ano", "COD_AUTOR"], as_index=False).agg(nome=("NOM_AUTOR", "first"), uf=("SGL_UF", "first"))
aut["n"] = aut.nome.map(nome_limpo)


# nomes parlamentares diferentes nas duas fontes, conferidos à mão
MANUAL = {("Paulo Pereira da Silva", "SP"): "141518", ("José Índio", "SP"): "74798"}


def achar(r):
    """Procura o autor entre quem votou no ano anterior (quando a emenda foi feita) ou no próprio ano."""
    if (r.nome.strip(), r.uf) in MANUAL:
        return MANUAL[r.nome.strip(), r.uf], "à mão"
    c = votos[votos.ano.isin([r.ano - 1, r.ano]) & votos.uf.eq(r.uf)]
    x = c[c.n == r.n]
    if len(x):
        return x.deputado_id.iloc[0], "nome"
    p = set(r.n.split())
    y = c[[p <= set(k.split()) or set(k.split()) <= p for k in c.n]]
    if y.deputado_id.nunique() == 1 and len(p) > 1:
        return y.deputado_id.iloc[0], "parte do nome"
    z = difflib.get_close_matches(r.n, c.n.unique().tolist(), 1, 0.85)
    if z:
        return c[c.n == z[0]].deputado_id.iloc[0], "nome parecido"
    return None, None


aut[["deputado_id", "como"]] = [achar(r) for r in aut.itertuples()]
# o mesmo código de autor em outro ano resolve o resto
porcod = aut.dropna(subset=["deputado_id"]).groupby("COD_AUTOR").deputado_id.agg(lambda s: s.mode().iloc[0])
falta = aut.deputado_id.isna()
aut.loc[falta, "deputado_id"] = aut[falta].COD_AUTOR.map(porcod)
aut.loc[falta & aut.deputado_id.notna(), "como"] = "código em outro ano"
print("ligação autor-deputado:", aut.como.fillna("sem ligação").value_counts().to_dict())
print("sem ligação:", aut[aut.deputado_id.isna()][["ano", "nome", "uf"]].drop_duplicates("nome").head(12).to_string(index=False))
dup = aut.dropna(subset=["deputado_id"]).duplicated(["ano", "deputado_id"], keep=False)
print("dois autores no mesmo deputado-ano:", int(dup.sum()))

# partido do autor no ano: o do ano da execução; sem ele, o do ano anterior; sem os dois, o da base da Câmara
pv = votos.set_index(["ano", "deputado_id"]).partido
pv = pv[~pv.index.duplicated()]
aut["partido"] = pd.Series(pv.reindex(pd.MultiIndex.from_arrays([aut.ano, aut.deputado_id])).to_numpy(), index=aut.index)
ant = pd.Series(pv.reindex(pd.MultiIndex.from_arrays([aut.ano - 1, aut.deputado_id])).to_numpy(), index=aut.index)
aut["partido"] = aut.partido.fillna(ant)
d = d.merge(aut[["ano", "COD_AUTOR", "deputado_id", "partido"]], on=["ano", "COD_AUTOR"], how="left")
d["partido"] = d.partido.fillna(d.SGL_PARTIDO.where(d.individual).map(lambda s: sigla(s) if isinstance(s, str) else None))

# ------------------------------------------------------------------ coligação e ministérios (Ipea / Acir Almeida)
m = pd.read_parquet(CHAMBER / "dados/gabinetes/ministros.parquet")
m["min_fim"] = m.min_fim.fillna(pd.Timestamp("2099-01-01"))
m["p"] = m.partido_pasta.map(lambda s: None if str(s).lower() in ("sfp", "ind", "nan", "none", "") else sigla(s))
ORGAO = {"22": "Agricultura", "24": "Ciência", "26": "Educação", "28": "Desenvolvimento, Indústria|Indústria, Comércio Ext",
         "30": "Justiça", "32": "Minas e Energia", "33": "Previdência", "35": "Relações Exteriores", "36": "Saúde",
         "38": "Trabalho", "39": "Transportes|Infraestrutura", "41": "Comunicações", "42": "Cultura", "44": "Meio Ambiente",
         "47": "Planejamento, ", "49": "Agrári|Política Fundiária", "51": "Esporte", "52": "Defesa",
         "53": "Integração|Desenvolvimento Regional", "54": "Turismo", "55": "Desenvolvimento Social e|Segurança Alimentar|Cidadania e Ação",
         "56": "Cidades", "58": "Pesca", "20": "Casa Civil", "25": "Fazenda|Economia", "40": "Trabalho",
         "64": "Direitos Humanos", "65": "Mulheres", "67": "Igualdade Racial", "81": "Direitos Humanos"}
coal, pasta = {}, {}
for ano in range(2002, 2021):
    ini, fim = pd.Timestamp(ano, 1, 1), pd.Timestamp(ano + 1, 1, 1)
    dias = (m.min_fim.clip(upper=fim) - m.min_inicio.clip(lower=ini)).dt.days.clip(lower=0)
    x = m.assign(dias=dias)[dias > 0]
    # coligação: partido que teve ministro em pelo menos metade do ano
    coal[ano] = {p for p, g in x.dropna(subset=["p"]).groupby("p")
                 if sum((g.min_inicio <= t).any() and ((g.min_inicio <= t) & (g.min_fim > t)).any()
                        for t in pd.date_range(ini, fim, freq="MS")[:12]) >= 6}
    for org, padrao in ORGAO.items():
        y = x[x.ministerio.str.contains(padrao, regex=True)]
        if len(y):
            s = y.fillna({"p": "np"}).groupby("p").dias.sum()
            pasta[ano, org] = s.idxmax()
print("coligação por ano:", *[f"{a}: {', '.join(sorted(c))}" for a, c in coal.items()], sep="\n  ")
d["org"] = d.UO.str[:2]
d["coligacao"] = [int(isinstance(p, str) and p in coal[a]) for p, a in zip(d.partido, d.ano)]
d["ministerio_coligacao"] = [int(pasta.get((a, o)) in coal[a]) for a, o in zip(d.ano, d.org)]
d["min_part_col"] = d.coligacao * d.ministerio_coligacao
d["municipio"] = (d.cod_loc.fillna("").str.fullmatch(r"\d{7}") & ~d.cod_loc.fillna("").str.endswith("00000")).astype(int)
d["urbanismo"], d["saude"], d["lazer"] = [d.FUN.eq(k).astype(int) for k in ("15", "10", "27")]
d["leg"] = d.ano.map(legislatura)

# ------------------------------------------------------------------ restos a pagar pagos no ano seguinte
rp = pd.read_parquet(DADOS / "rp_pagos.parquet")
rp["funcional"] = rp[["FUN", "SUB", "PROG", "ACAO", "SUBT"]].agg(".".join, axis=1)
rp["ano"] = rp.ano_pag - 1
d = d.merge(rp.groupby(["ano", "UO", "funcional"], as_index=False).rp.sum().rename(columns={"rp": "rp_t1"}), on=["ano", "UO", "funcional"], how="left")
tem_rp = d.ano.isin(rp.ano.unique())
d["rp_t1"] = d.rp_t1.fillna(0).where(tem_rp)
# linha exata: a emenda é (quase) toda a dotação da linha, então a execução da linha é a da emenda
d["exata"] = d.singular & d["dot"].gt(0) & d.valor.ge(0.99 * d["dot"])
d.drop(columns=["nome", "NOM_AUTOR"]).to_parquet(DADOS / "estagio1.parquet", index=False)

# ------------------------------------------------------------------ base deputado x ano
s = d[d.deputado & d.deputado_id.notna()]
g = s.groupby(["ano", "deputado_id"])
P = g.agg(partido=("partido", "first"), uf=("SGL_UF", "first"), coligacao=("coligacao", "first"), n_emendas=("valor", "size"),
          n_singulares=("singular", "sum"), prop_min_col=("min_part_col", "mean"), prop_municipio=("municipio", "mean"))
for nome, marca in (("s", "singular"), ("e", "exata")):
    x = s[s[marca]].groupby(["ano", "deputado_id"])
    P[f"n_{nome}"] = x.size()
    for c in ("valor", "emp", "liq", "pago", "rp_t1"):
        P[f"{c}_{nome}"] = x[c].sum(min_count=1)
    P[f"n_liq_{nome}"] = s[s[marca] & s.liq.gt(0)].groupby(["ano", "deputado_id"]).size()
    P[f"prop_municipio_{nome}"] = x.municipio.mean()
    P[f"prop_min_col_{nome}"] = x.min_part_col.mean()
P = P.reset_index()
v = votos.assign(apoio=np.where(votos.n_votos >= 5, votos.n_com_governo / votos.n_votos.where(votos.n_votos > 0), np.nan))
v = v.drop_duplicates(["ano", "deputado_id"])
P = P.merge(v.assign(ano=v.ano + 1)[["ano", "deputado_id", "apoio"]].rename(columns={"apoio": "apoio_t1"}), on=["ano", "deputado_id"], how="left")
P["esquerda"] = P.partido.isin(ESQUERDA).astype(int)
P["esquerda_estrita"] = P.partido.isin(ESQUERDA_ESTRITA).astype(int)
# presidência ou vice de comissão (só de 2007 em diante)
o = pd.concat(pd.read_parquet(CHAMBER / f"dados/leg{l}/deputados_orgaos.parquet") for l in (53, 54, 55, 56))
o = o[o.titulo.str.contains("Presidente") & o.tipoOrgao.str.startswith("Comissão") & ~o.tipoOrgao.str.contains("Diretora")]
o["i"], o["f"] = pd.to_datetime(o.dataInicio), pd.to_datetime(o.dataFim).fillna(pd.Timestamp("2021-01-31"))
pres = {(a, str(i)) for i, x, y in zip(o.id, o.i, o.f) for a in range(max(2007, x.year), min(2020, y.year) + 1)
        if min(y, pd.Timestamp(a, 12, 31)) - max(x, pd.Timestamp(a, 1, 1)) >= pd.Timedelta(days=30)}
P["comissao"] = [float((a, i) in pres) if a >= 2007 else np.nan for a, i in zip(P.ano, P.deputado_id)]
P.round(4).to_csv(INSUMOS / "painel_deputado_ano.csv", index=False)
print(P.groupby("ano").agg(dep=("partido", "size"), com_singular=("n_s", "count"), apoio=("apoio_t1", "mean"), tem_apoio=("apoio_t1", "count"),
                           colig=("coligacao", "mean"), esq=("esquerda", "mean"), com=("comissao", "mean")).round(2).to_string())
