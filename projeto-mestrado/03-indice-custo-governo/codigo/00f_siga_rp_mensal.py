"""Passo 00f: empenho e pago mensal das emendas (RP 6 a 9) no SIGA Brasil, 2014-2026,
e comparação com o empenho mensal do gold (RP 6, data dt_reserva).

Entrada: insumos/siga/siga_rp_mensal_2014_2026.csv (exportado do Painel Especialista,
"Gráficos customizados": Ano SIAFI x Mês x Resultado EOF (Cód) x Empenhado x Pago).
Saídas: insumos/siga/comparacao_rp6_siga_gold.csv e
        insumos/siga/serie_empenho_individuais_2010_2026.csv
"""
import pandas as pd
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "insumos"
s = pd.read_csv(B / "siga/siga_rp_mensal_2014_2026.csv")
rp6 = s[s.rp == 6].pivot_table(index="mes", columns="ano", values="empenhado_mi", aggfunc="sum").fillna(0)

g = pd.read_csv(B / "emendas_rp6_empenho_mensal_gold.csv", index_col=0)
g = g[~g.index.isin(["Sem data / fora do ano", "Total", "Empenhado (dim_emenda)"])]
g.index = g.index.astype(float).astype(int)
g.columns = g.columns.astype(int)

linhas = []
for ano in range(2015, 2027):
    for mes in range(1, 13):
        sv = rp6.get(ano, pd.Series(dtype=float)).get(mes, 0.0)
        gv = g[ano].get(mes, 0.0) if ano in g.columns else float("nan")
        linhas.append(dict(ano=ano, mes=mes, siga=round(sv, 1), gold=round(gv, 1)))
c = pd.DataFrame(linhas)
c["dif"] = (c.siga - c.gold).round(1)
c.to_csv(B / "siga/comparacao_rp6_siga_gold.csv", index=False)
print(c.groupby("ano")[["siga", "gold"]].sum().round(1).assign(
    razao=lambda d: (d.siga / d.gold).round(3),
    dif_abs_mensal=c.assign(a=c.dif.abs()).groupby("ano").a.sum().round(1)))

# Série única: 2010-2013 = linhas exclusivas (réplica da Tab3 do Senado); 2014+ = RP 6 do SIGA
ex = pd.read_csv(B / "siga/empenho_mensal_exclusivas_2010_2014.csv")

ex = ex[(ex.grupo == "exclusiva") & (ex.ano <= 2013)]
a = ex[["ano", "mes", "empenhado_mi", "pago_mi"]].assign(fonte="SIGA, linhas exclusivas de emenda (réplica Tab3 OD16)")
r6 = s[(s.rp == 6)].groupby(["ano", "mes"])[["empenhado_mi", "pago_mi"]].sum().reset_index()
full = pd.MultiIndex.from_product([range(2014, 2027), range(1, 13)], names=["ano", "mes"])
r6 = r6.set_index(["ano", "mes"]).reindex(full, fill_value=0).reset_index().assign(fonte="SIGA, RP 6 (Resultado EOF)")
serie = pd.concat([a, r6], ignore_index=True)
serie = serie.merge(g.stack().rename("gold_empenho_mi").reset_index().rename(columns={"level_0": "mes", "level_1": "ano"}),
                    on=["ano", "mes"], how="left")
serie.to_csv(B / "siga/serie_empenho_individuais_2010_2026.csv", index=False)
print(serie.groupby("ano")[["empenhado_mi", "pago_mi"]].sum().round(1))
