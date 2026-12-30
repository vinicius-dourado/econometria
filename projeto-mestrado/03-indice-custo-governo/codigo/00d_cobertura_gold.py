"""Passo 0d: emendas individuais (RP-6) de 2015 em diante, por ano de pagamento, com o gold do
emendas-parlamentares (gs://dados-emendas-parlamentares/data/gold; chave em GCS_SA_KEY_JSON).

Valor aprovado e empenhado: emendas/dim_emenda (SIGA, por emenda). Pagamento: emendas/fato_parte, que traz
cada parte da emenda com o valor pago e a data do 1º pagamento (ordem bancária, desembolso do convênio ou,
na saúde fundo a fundo, o depósito do FNS). O ano do pagamento menos o ano da emenda dá t, t+1, t+2...
Limite: uma parte paga em parcelas de anos diferentes cai inteira no ano da 1ª parcela.
Usa o helper gold() da pasta 01. Saída: insumos/emendas_rp6_pagamento_por_ano_gold.csv (% do autorizado).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "01-experimentos-caps-02-03" / "codigo"))
from comum import gold  # noqa: E402

e = gold("emendas/dim_emenda")
e = e[e.rp == 6]
f = gold("emendas/fato_parte")
f = f[(f.rp == 6) & (f.valor_pago > 0)].drop(columns="ano", errors="ignore")
f = f.merge(e[["codigo_emenda", "ano"]], on="codigo_emenda")
f["dt"] = pd.to_datetime(f.dt_primeiro_pagamento.fillna(f.dt_deposito))
k = f.dt.dt.year - f.ano
f["quando"] = np.select([f.dt.isna(), k <= 0, k == 1, k == 2], ["sem_data", "t", "t1", "t2"], "t3_ou_mais")

a = e.groupby("ano")[["valor_autorizado", "valor_empenhado", "valor_pago"]].sum()
p = f.pivot_table(index="ano", columns="quando", values="valor_pago", aggfunc="sum").fillna(0)
out = pd.DataFrame({"autorizado_bi": a.valor_autorizado / 1e9,
                    "empenhado_pct": 100 * a.valor_empenhado / a.valor_autorizado})
for c in ["t", "t1", "t2", "t3_ou_mais", "sem_data"]:
    out[f"pago_{c}_pct"] = 100 * p.get(c, 0) / a.valor_autorizado
out["pago_total_pct"] = 100 * p.sum(axis=1) / a.valor_autorizado
out = out.round(1).reset_index()
out.to_csv(Path(__file__).resolve().parents[1] / "insumos" / "emendas_rp6_pagamento_por_ano_gold.csv", index=False)
print(out.to_string(index=False))
