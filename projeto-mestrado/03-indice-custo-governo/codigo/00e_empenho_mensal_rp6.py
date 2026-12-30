"""Empenho mensal das emendas individuais (RP 6), no formato da Tabela 3 do
Orçamento em Discussão nº 16 (Senado, 2015): R$ milhões nominais, por mês do empenho.

Fonte: gold do emendas-parlamentares (emendas/fato_parte). Cada parte de emenda
traz o valor reservado (empenhado) e a data da reserva (dt_reserva). Partes tipo
'ne' (empenho comum) e 'plano_acao' (transferência especial, o "Pix").
O gold começa em 2015: 2010-2014 não dá para refazer com ele.
"""
import sys
from pathlib import Path
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "01-experimentos-caps-02-03" / "codigo"))
import comum  # noqa: E402

f = comum.gold("emendas/fato_parte")
f = f[(f.rp == 6) & f.tipo_parte.isin(["ne", "plano_acao"]) & f.ano_emenda.notna()].copy()
f["dt"] = pd.to_datetime(f.dt_reserva)
f["ano"] = f.ano_emenda.astype(int)
f["mes"] = f.dt.dt.month
# empenho com data fora do ano da emenda (não deveria haver) ou sem data
f.loc[f.dt.dt.year != f.ano, "mes"] = 0
tab = f.pivot_table(index="mes", columns="ano", values="valor_reservado", aggfunc="sum").fillna(0) / 1e6
tab.index = ["Sem data / fora do ano" if m == 0 else m for m in tab.index]
dim = comum.gold("emendas/dim_emenda")
emp = dim[dim.rp == 6].groupby("ano").valor_empenhado.sum() / 1e6
tab.loc["Total"] = tab.sum()
tab.loc["Empenhado (dim_emenda)"] = emp.reindex(tab.columns)
saida = AQUI.parent / "insumos" / "emendas_rp6_empenho_mensal_gold.csv"
tab.round(1).to_csv(saida)
print(tab.round(1).to_string())
