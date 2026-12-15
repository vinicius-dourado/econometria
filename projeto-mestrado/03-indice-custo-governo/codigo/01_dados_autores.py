"""Passo 1: baixa o pacote de replicação dos autores e extrai os três componentes do ICG, mês a mês.

Saída: dados/componentes_autores.parquet (1995-01 a 2017-09) e dados/icg_autores.parquet (os escores
que os autores publicaram, 1995-01 a 2016-12). Imprime também os problemas que achamos nos dados.
"""
import warnings

import numpy as np
import pandas as pd

from comum import DADOS, baixar_dataverse, mandato, br

warnings.filterwarnings("ignore")

xlsx = baixar_dataverse("dataset_coalmngm_brazil_v8.xlsx")
rds = baixar_dataverse("ICG_scores.rds")

# A planilha tem 6 linhas de cabeçalho (número, status, tipo, rótulo...) antes dos nomes das variáveis,
# como no script R dos autores: read_excel(..., skip = 6)
v8 = pd.read_excel(xlsx, sheet_name="dados", skiprows=6)
v8 = v8[v8.term.notna()].copy()
v8["data"] = pd.to_datetime(dict(year=v8.year.astype(int), month=v8.month.astype(int), day=1))

comp = pd.DataFrame({
    "data": v8.data,
    "ministerios": v8.cabinet_size,          # ministérios + secretarias e órgãos com status de ministério
    "gasto": v8.tot_expen,                   # despesa liquidada somada de todos os ministérios (R$ de 2014)
    "emendas": v8.tot_amen,                  # emendas individuais executadas no mês (R$ de 2014)
    "gasto_previdencia": v8.expen_msw,       # só para o diagnóstico abaixo
})
comp = comp[comp.data >= "1995-01-01"].reset_index(drop=True)
comp["mandato"] = mandato(comp.data)
comp.to_parquet(DADOS / "componentes_autores.parquet")

import pyreadr  # lê o formato .rds do R
icg = list(pyreadr.read_r(rds).values())[0]
ano = icg.date_yearmon.round(6)
icg["data"] = pd.to_datetime(dict(year=np.floor(ano + 1e-6).astype(int),
                                  month=(np.round((ano - np.floor(ano + 1e-6)) * 12) + 1).astype(int), day=1))
icg = icg[["data", "ICG100", "ICG_coal", "ICG_pres"]].rename(
    columns={"ICG100": "icg_autores", "ICG_coal": "icg_autores_coalizao", "ICG_pres": "icg_autores_presidente"})
icg.to_parquet(DADOS / "icg_autores.parquet")

print("=" * 90)
print("DADOS DOS AUTORES (pacote de replicação de Pereira, Bertholini e Melo 2022, Harvard Dataverse)")
print("=" * 90)
print(f"Componentes: {comp.data.min():%Y-%m} a {comp.data.max():%Y-%m} ({len(comp)} meses).")
print(f"Escores publicados do ICG: {icg.data.min():%Y-%m} a {icg.data.max():%Y-%m} ({len(icg)} meses).")

anual = comp.assign(ano=comp.data.dt.year).groupby("ano").agg(
    ministerios=("ministerios", "mean"), gasto_bi=("gasto", "sum"), emendas_bi=("emendas", "sum"),
    meses_com_emendas=("emendas", "count"), previdencia_bi=("gasto_previdencia", "sum"))
anual[["gasto_bi", "emendas_bi", "previdencia_bi"]] /= 1e9
print("\nTotais por ano (R$ bilhões de 2014; ministérios = média dos 12 meses):")
print(anual.round(2).to_string())

print("\nPROBLEMA 1. Emendas sem dado em 1995 e 1996: a série dos autores começa em janeiro de 1997.")
print("  -> O artigo diz que o índice cobre 1995-2013; nesses dois anos o componente de emendas não existe.")
e = anual.emendas_bi
print("\nPROBLEMA 2. Unidade das emendas muda no meio da série:")
print(f"  1997-1998: R$ {br(e.loc[1997:1998].mean())} bi/ano; 1999-2001: R$ {br(e.loc[1999:2001].mean(), 0)} bi/ano;"
      f" 2002-2005: R$ {br(e.loc[2002:2005].mean())} bi/ano; 2006-2013: R$ {br(e.loc[2006:2013].mean())} bi/ano.")
print("  -> Em 1999-2001 o valor é ~1.000 vezes maior que antes e depois (e maior que todo o orçamento),")
print("     em 2002-2005 ~20 vezes maior. É erro de unidade ou de deflação na planilha, não gasto de verdade.")
print("     Como o índice usa o logaritmo, isso vira um salto de ~7 unidades de log nesses anos.")
g = comp.set_index("data")
media = lambda a, b, col="gasto": g.loc[a:b, col].mean() / 1e9
print("\nPROBLEMA 3. A Previdência sai do gasto ministerial entre o fim de 2015 e 2016:")
print(f"  gasto total médio por mês: jan-set/2015 R$ {br(media('2015-01', '2015-09'), 0)} bi; out/2015-dez/2016 "
      f"R$ {br(media('2015-10', '2016-12'), 0)} bi; 2017 R$ {br(media('2017-01', '2017-09'), 0)} bi.")
print(f"  gasto da Previdência por mês: 2015 R$ {br(media('2015-01', '2015-12', 'gasto_previdencia'), 0)} bi; "
      f"fev-dez/2016 R$ {br(media('2016-02', '2016-12', 'gasto_previdencia'))} bi.")
print("  -> Em out/2015 a Previdência foi fundida ao Trabalho (MTPS); em 2016 foi para a Fazenda e o INSS para o")
print("     MDS. A planilha não acompanhou as mudanças: o maior gasto da Esplanada (as aposentadorias) some da")
print("     soma. Parte da queda do ICG no fim de Dilma 2 e em Temer, nos dados dos autores, é esse buraco.")
