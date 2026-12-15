"""Passo 3: monta os componentes de janeiro de 1995 a novembro de 2026, emendando os dados dos autores
(até 2013) com dados públicos (de 2014 em diante), e trata os problemas achados no passo 1.

Componentes do índice original (o do artigo):
- ministérios: dados dos autores até set/2017; depois, insumos/ministerios_linha_do_tempo.csv;
- gasto ministerial (real): dados dos autores até dez/2013; depois, a despesa liquidada de todos os órgãos
  superiores no Portal da Transparência, menos a Fazenda, em reais de 2014 (IPCA) e multiplicada pela razão
  média entre as fontes em jan/2014-set/2015;
- emendas individuais: dados dos autores até dez/2015 e RP-6 paga do gold de jan/2016 em diante.

Tratamentos (seções 5 e 6 do GUIA):
1. emendas de fev/1999 a dez/2001: divididas por 1.000 (a planilha dos autores tem, nesses meses, exatamente
   1.000 vezes o valor da aba de origem, `emendas_mens`);
2. emendas de 1995-1996 (não existem) e de 2002-2005 (outro conceito, 10 a 30 vezes maiores): faltantes;
3. gasto sem a Previdência (aposentadorias do INSS não são moeda de coalizão) e como % do PIB (tira a inflação
   e o crescimento da economia de uma vez);
4. ministérios ocupados por partidos aliados (fora o partido do presidente e os ministros sem partido), pelos
   gabinetes do Ipea (Acir Almeida, Nota Técnica 53/2021), até abr/2024; depois, o último gabinete;
5. emendas discricionárias: até 2013, as individuais (todas discricionárias); 2017-2019, as de bancada (RP-7,
   impositivas só a partir de 2020); 2020 em diante, comissão (RP-8) + relator (RP-9). 2014-2016 sem dado.
   Valores anuais do SIGA (ano da LOA), repartidos igualmente pelos 12 meses.

Saída: dados/componentes_estendidos.parquet e resultados/componentes_anuais.md
"""
import re
import warnings

import numpy as np
import pandas as pd

from comum import DADOS, INSUMOS, RESULTADOS, PARTIDO_PRESIDENTE, deflator_ipca, mandato, br, tabela_md

warnings.filterwarnings("ignore")

FIM = "2026-11-01"                    # último mês completo nas duas fontes públicas (consulta de 15/12/2026)
SOBREPOSICAO = ("2014-01-01", "2015-09-01")   # meses com as duas fontes de gasto e a planilha sem o buraco
EMENDAS_X1000 = ("1999-02-01", "2001-12-01")
EMENDAS_OUTRO_CONCEITO = ("2002-01-01", "2005-12-01")

aut = pd.read_parquet(DADOS / "componentes_autores.parquet").set_index("data")
meses = pd.date_range("1995-01-01", FIM, freq="MS")
c = pd.DataFrame(index=meses)
c.index.name = "data"
fator = deflator_ipca(meses.to_series()).values          # nominal -> reais de 2014

# --- Ministérios (total)
lt = pd.read_csv(INSUMOS / "ministerios_linha_do_tempo.csv", parse_dates=["inicio"])
pos = np.searchsorted(lt.inicio.values, meses.values, side="right") - 1
c["ministerios"] = aut.ministerios.reindex(meses)
depois = meses > aut.index.max()
c.loc[depois, "ministerios"] = lt.n_ministerios.values[pos[depois]]

# --- Ministérios de partidos aliados (gabinetes do Ipea)
gab = pd.read_csv(INSUMOS / "gabinetes_ipea.csv", parse_dates=["inicio"])
pres = pd.DataFrame(PARTIDO_PRESIDENTE, columns=["inicio", "partido"])
pres["inicio"] = pd.to_datetime(pres.inicio)
meio_mes = meses + pd.Timedelta(days=14)              # composição no dia 15 de cada mês
g = gab.iloc[np.searchsorted(gab.inicio.values, meio_mes.values, side="right") - 1].reset_index(drop=True)
p_pres = pres.partido.values[np.searchsorted(pres.inicio.values, meio_mes.values, side="right") - 1]
aliados, do_presidente, sem_partido = [], [], []
for txt, pp in zip(g.partidos_ministros_cadeiras, p_pres):
    contagem = {p: int(n) for p, n, _ in re.findall(r"([^;()]+)\((\d+),(\d+)\)", txt)}
    sem_partido.append(contagem.pop("np", 0))
    do_presidente.append(contagem.pop(pp, 0) if pp else 0)
    aliados.append(sum(contagem.values()))
c["ministerios_aliados"] = aliados
c["ministerios_partido_presidente"] = do_presidente
c["ministerios_sem_partido"] = sem_partido
c["proporcionalidade_ipea"] = g.prop_v1.values

# --- Gasto ministerial
po = pd.read_csv(INSUMOS / "portal_despesa_orgao_mensal.csv")
po.index = pd.to_datetime(dict(year=po.ano, month=po.mes, day=1))
f_po = deflator_ipca(po.index.to_series()).values
sob = slice(*SOBREPOSICAO)
g_portal = (po.liquidado_total_mi - po.liquidado_fazenda_mi) * 1e6 * f_po
g_portal_sp = (po.liquidado_total_mi - po.liquidado_fazenda_mi - po.liquidado_previdencia_mi) * 1e6 * f_po
aut_sp = aut.gasto - aut.gasto_previdencia.fillna(0)
razao = (aut.gasto[sob] / g_portal[sob]).mean()
razao_sp = (aut_sp[sob] / g_portal_sp[sob]).mean()
c["gasto"] = aut.gasto.reindex(meses)
c.loc["2014-01-01":, "gasto"] = (g_portal * razao).reindex(meses)["2014-01-01":]
c["gasto_sem_previdencia"] = aut_sp.reindex(meses)
c.loc["2014-01-01":, "gasto_sem_previdencia"] = (g_portal_sp * razao_sp).reindex(meses)["2014-01-01":]
pib = pd.read_csv(INSUMOS / "pib_mensal_bcb4380.csv")
pib.index = pd.to_datetime(dict(year=pib.ano, month=pib.mes, day=1))
pib_nominal = pib.pib_nominal_mi.reindex(meses).values * 1e6
c["gasto_pct_pib"] = c.gasto / fator / pib_nominal * 100                  # real de 2014 -> nominal -> % do PIB
c["gasto_sem_previdencia_pct_pib"] = c.gasto_sem_previdencia / fator / pib_nominal * 100

# --- Emendas individuais (RP-6)
em = pd.read_csv(INSUMOS / "emendas_rp6_pagas_mensal.csv")
em.index = pd.to_datetime(dict(year=em.ano, month=em.mes, day=1))
c["emendas_original"] = aut.emendas.reindex(meses)
c.loc["2016-01-01":, "emendas_original"] = (em.rp6_pago_mi * 1e6 * deflator_ipca(em.index.to_series()).values
                                            ).reindex(meses)["2016-01-01":]
c["emendas"] = c.emendas_original
c.loc[EMENDAS_X1000[0]:EMENDAS_X1000[1], "emendas"] /= 1000
c.loc[EMENDAS_OUTRO_CONCEITO[0]:EMENDAS_OUTRO_CONCEITO[1], "emendas"] = np.nan

# --- Emendas discricionárias
rp = pd.read_csv(INSUMOS / "emendas_pagas_por_rp_anual.csv").set_index("ano").fillna(0)
disc_anual = pd.Series(np.nan, index=range(2014, 2027))
for a in rp.index:
    if 2017 <= a <= 2019:
        disc_anual[a] = rp.loc[a, "rp7_pago_mi"]
    elif a >= 2020:
        disc_anual[a] = rp.loc[a, "rp8_pago_mi"] + rp.loc[a, "rp9_pago_mi"]
anos = meses.year
nominal_mes = np.array([disc_anual.get(a, np.nan) for a in anos]) * 1e6 / 12
media_fator_ano = pd.Series(fator, index=meses).groupby(anos).transform("mean").values
c["emendas_discricionarias"] = c.emendas.where(anos <= 2013)
c.loc[anos >= 2014, "emendas_discricionarias"] = (nominal_mes * media_fator_ano)[anos >= 2014]

c["fonte_gasto"] = np.where(meses < pd.Timestamp("2014-01-01"), "autores", "Portal da Transparência")
c["fonte_emendas"] = np.select([c.emendas.isna(), meses < pd.Timestamp("2016-01-01")], ["faltante", "autores"],
                               "gold RP-6")
c["mandato"] = mandato(meses.to_series()).values
c.reset_index().to_parquet(DADOS / "componentes_estendidos.parquet")

print("=" * 90)
print(f"COMPONENTES EMENDADOS E TRATADOS, {meses[0]:%Y-%m} a {meses[-1]:%Y-%m} ({len(meses)} meses)")
print("=" * 90)
print(f"\nGasto: razão média planilha/Portal em {SOBREPOSICAO[0][:7]} a {SOBREPOSICAO[1][:7]} = {br(razao, 3)} "
      f"(sem a Previdência: {br(razao_sp, 3)})")
print(f"  -> A planilha soma {br((razao - 1) * 100, 0)}% a mais que o Portal sem a Fazenda. Multiplicamos o Portal")
print("     por essa razão para continuar no mesmo nível; no log, isso só desloca a série.")
cor = np.corrcoef(np.log(aut.gasto[sob]), np.log(g_portal[sob]))[0, 1]
print(f"  correlação mês a mês do log nas duas fontes: {br(cor, 2)} (andam juntas no ano, não no mês).")
print("\nEmendas: fev/1999-dez/2001 divididas por 1.000; 1995-1996 e 2002-2005 faltantes.")
print(f"  soma anual corrigida (R$ bi de 2014): 1998 {br(c.emendas['1998'].sum() / 1e9)}; "
      f"1999 {br(c.emendas['1999'].sum() / 1e9)}; 2000 {br(c.emendas['2000'].sum() / 1e9)}; "
      f"2001 {br(c.emendas['2001'].sum() / 1e9)}; 2006 {br(c.emendas['2006'].sum() / 1e9)}")
print("  -> Depois da divisão, 1999-2001 fica no mesmo patamar de 1997-1998 e de 2006: o erro era só a unidade.")

anual = c.groupby(c.index.year).agg(
    ministerios=("ministerios", "mean"), aliados=("ministerios_aliados", "mean"),
    gasto=("gasto", "sum"), gasto_sp_pib=("gasto_sem_previdencia_pct_pib", "mean"),
    emendas=("emendas", lambda x: x.sum(min_count=1)), disc=("emendas_discricionarias", lambda x: x.sum(min_count=1)))
anual[["gasto", "emendas", "disc"]] /= 1e9
anual.index.name = "ano"
anual.columns = ["ministérios", "ministérios de aliados", "gasto (R$ bi de 2014)",
                 "gasto sem Previdência (% do PIB)", "emendas RP-6 (R$ bi de 2014)",
                 "emendas discricionárias (R$ bi de 2014)"]
print("\nPor ano (ministérios = média dos meses; % do PIB = média mensal):")
print(anual.round(1).to_string())
with open(RESULTADOS / "componentes_anuais.md", "w") as f:
    f.write("# Componentes do ICG por ano (1995-2013: dados dos autores; 2014 em diante: dados públicos)\n\n")
    f.write("Emendas: fev/1999-dez/2001 divididas por 1.000; 1995-1996 e 2002-2005 faltantes. Ministérios de aliados: "
            "gabinetes do Ipea (até abr/2024, depois o último gabinete). 2026 vai até novembro.\n\n")
    f.write(tabela_md(anual.round(1)) + "\n")
