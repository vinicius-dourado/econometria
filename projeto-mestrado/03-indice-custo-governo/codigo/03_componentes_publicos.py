"""Passo 3: monta os três componentes de janeiro de 1995 a novembro de 2026, emendando os dados dos autores
(até 2013) com dados públicos (de 2014 em diante).

Componente por componente:
- ministérios: dados dos autores até set/2017 (último mês da planilha); depois, a linha do tempo de
  insumos/ministerios_linha_do_tempo.csv (contagem usual de pastas com status de ministério);
- gasto ministerial: dados dos autores até dez/2013; de jan/2014 em diante, a despesa liquidada de todos os
  órgãos superiores do Portal da Transparência, menos o Ministério da Fazenda (onde ficam a dívida pública e as
  transferências constitucionais), em reais de 2014 pelo IPCA e multiplicada pela razão média entre as duas
  fontes nos meses em que ambas existem e a planilha ainda está boa (jan/2014 a set/2015);
- emendas: dados dos autores até dez/2015; de jan/2016 em diante, o pagamento das emendas individuais (RP-6)
  do gold do emendas-parlamentares, em reais de 2014 pelo IPCA. As emendas de 1999-2005 da planilha
  (infladas por erro de unidade, ver passo 1) são marcadas como faltantes.

Saída: dados/componentes_estendidos.parquet e resultados/componentes_anuais.md
"""
import warnings

import numpy as np
import pandas as pd

from comum import DADOS, INSUMOS, RESULTADOS, deflator_ipca, mandato, br, tabela_md

warnings.filterwarnings("ignore")

FIM = "2026-11-01"                    # último mês completo nas duas fontes públicas (consulta de 15/12/2026)
SOBREPOSICAO = ("2014-01-01", "2015-09-01")   # meses com as duas fontes de gasto e a planilha sem o buraco
ANOS_EMENDAS_INFLADAS = (1999, 2005)

aut = pd.read_parquet(DADOS / "componentes_autores.parquet").set_index("data")
meses = pd.date_range("1995-01-01", FIM, freq="MS")
c = pd.DataFrame(index=meses)
c.index.name = "data"

# --- Ministérios
lt = pd.read_csv(INSUMOS / "ministerios_linha_do_tempo.csv", parse_dates=["inicio"])
pos = np.searchsorted(lt.inicio.values, meses.values, side="right") - 1
c["ministerios"] = aut.ministerios.reindex(meses)
c.loc[meses > aut.index.max(), "ministerios"] = lt.n_ministerios.values[pos[meses > aut.index.max()]]
c["fonte_ministerios"] = np.where(meses <= aut.index.max(), "autores", "linha do tempo")

# --- Gasto ministerial
po = pd.read_csv(INSUMOS / "portal_despesa_orgao_mensal.csv")
po.index = pd.to_datetime(dict(year=po.ano, month=po.mes, day=1))
gasto_portal = (po.liquidado_total_mi - po.liquidado_fazenda_mi) * 1e6 * deflator_ipca(po.index.to_series()).values
sob = slice(*SOBREPOSICAO)
razao = (aut.gasto[sob] / gasto_portal[sob]).mean()
c["gasto"] = aut.gasto.reindex(meses)
c.loc["2014-01-01":, "gasto"] = (gasto_portal * razao).reindex(meses)["2014-01-01":]
# Variante de robustez: gasto sem a Previdência (aposentadorias do INSS, gasto obrigatório que cresce sozinho)
gasto_portal_sp = ((po.liquidado_total_mi - po.liquidado_fazenda_mi - po.liquidado_previdencia_mi) * 1e6
                   * deflator_ipca(po.index.to_series()).values)
aut_sp = aut.gasto - aut.gasto_previdencia.fillna(0)
razao_sp = (aut_sp[sob] / gasto_portal_sp[sob]).mean()
c["gasto_sem_previdencia"] = aut_sp.reindex(meses)
c.loc["2014-01-01":, "gasto_sem_previdencia"] = (gasto_portal_sp * razao_sp).reindex(meses)["2014-01-01":]
c["fonte_gasto"] = np.where(meses < pd.Timestamp("2014-01-01"), "autores", "Portal da Transparência")

# --- Emendas individuais
em = pd.read_csv(INSUMOS / "emendas_rp6_pagas_mensal.csv")
em.index = pd.to_datetime(dict(year=em.ano, month=em.mes, day=1))
emendas_gold = em.rp6_pago_mi * 1e6 * deflator_ipca(em.index.to_series()).values
c["emendas"] = aut.emendas.reindex(meses)
c.loc["2016-01-01":, "emendas"] = emendas_gold.reindex(meses)["2016-01-01":]
infladas = c.index.year.isin(range(ANOS_EMENDAS_INFLADAS[0], ANOS_EMENDAS_INFLADAS[1] + 1))
c["emendas_original"] = c.emendas
c.loc[infladas, "emendas"] = np.nan
c["fonte_emendas"] = np.select([c.emendas.isna(), meses < pd.Timestamp("2016-01-01")],
                               ["faltante", "autores"], "gold RP-6")
c["mandato"] = mandato(c.index.to_series()).values
c.reset_index().to_parquet(DADOS / "componentes_estendidos.parquet")

print("=" * 90)
print(f"COMPONENTES EMENDADOS, {meses[0]:%Y-%m} a {meses[-1]:%Y-%m} ({len(meses)} meses)")
print("=" * 90)
print(f"\nGasto: razão média planilha/Portal em {SOBREPOSICAO[0][:7]} a {SOBREPOSICAO[1][:7]} = {br(razao, 3)}")
print(f"  -> A planilha soma {br((razao - 1) * 100, 0)}% a mais que o Portal sem a Fazenda (a definição de")
print("     'gasto ministerial' dos autores inclui algo da Fazenda que não sabemos separar). Multiplicamos a")
print("     série do Portal por essa razão para que ela continue no mesmo nível; no log, isso só desloca a série.")
cor = np.corrcoef(np.log(aut.gasto[sob]), np.log(gasto_portal[sob]))[0, 1]
print(f"  (sem a Previdência, a razão é {br(razao_sp, 3)})")
print(f"  correlação mês a mês do log nas duas fontes: {br(cor, 2)} (os dois andam juntos no ano, não no mês:")
print("  a planilha usa o mês de lançamento e o Portal reclassifica tudo pela estrutura atual de órgãos).")
a2015 = aut.emendas["2015"].sum() / 1e9
g2016 = c.emendas["2016"].sum() / 1e9
print(f"\nEmendas: planilha 2015 R$ {br(a2015)} bi; gold 2016 R$ {br(g2016)} bi (reais de 2014). Sem salto de nível.")

anual = c.groupby(c.index.year).agg(ministerios=("ministerios", "mean"), gasto=("gasto", "sum"),
                                     emendas=("emendas", "sum"), meses_emendas=("emendas", "count"))
anual[["gasto", "emendas"]] /= 1e9
anual.loc[anual.meses_emendas == 0, "emendas"] = np.nan
anual = anual.drop(columns="meses_emendas")
anual.index.name = "ano"
anual.columns = ["ministérios (média)", "gasto (R$ bi de 2014)", "emendas RP-6 (R$ bi de 2014)"]
print("\nPor ano:")
print(anual.round(1).to_string())
print("  -> 2020: o gasto salta com o auxílio emergencial da pandemia (pago pelo MDS/Cidadania). 2023 em diante:")
print("     a cota de emendas individuais dobra (EC 126/2022) e os ministérios voltam ao nível de Dilma.")
with open(RESULTADOS / "componentes_anuais.md", "w") as f:
    f.write("# Componentes do ICG por ano (1995-2013: dados dos autores; 2014 em diante: dados públicos)\n\n")
    f.write("Emendas de 1999-2005 omitidas (erro de unidade na planilha dos autores); 2026 vai até novembro.\n\n")
    f.write(tabela_md(anual.round(1)) + "\n")
