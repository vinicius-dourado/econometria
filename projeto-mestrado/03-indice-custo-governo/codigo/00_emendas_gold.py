"""Passo 0 (opcional): agrega o pagamento das emendas individuais (RP-6) por mês, a partir do gold do
emendas-parlamentares, e grava insumos/emendas_rp6_pagas_mensal.csv (já versionado no repositório).

Só precisa rodar de novo para atualizar a série. Lê a tabela emendas/fato_parte pelo comum.py da pasta 01
(bucket privado, conta de serviço só de leitura em GCS_SA_KEY_JSON, ou cópia local em GOLD_DIR).

Data do pagamento: dt_primeiro_pagamento (ordem bancária) ou, na saúde fundo a fundo, dt_deposito.
O valor pago de cada parte é atribuído ao mês do primeiro pagamento (aproximação: uma parte paga em
várias vezes conta toda no primeiro mês). O gold cobre as emendas de 2015 em diante; os pagamentos datados
começam em 2016.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "01-experimentos-caps-02-03" / "codigo"))
from comum import gold  # noqa: E402  (o comum da pasta 01)

INSUMOS = Path(__file__).resolve().parent.parent / "insumos"
p = gold("emendas/fato_parte")
p = p[p.rp == 6].copy()
p["dt"] = pd.to_datetime(p.dt_primeiro_pagamento).fillna(pd.to_datetime(p.dt_deposito))
p = p[p.dt.notna() & (p.dt >= "2016-01-01")]
m = (p.groupby([p.dt.dt.year.rename("ano"), p.dt.dt.month.rename("mes")]).valor_pago.sum() / 1e6).round(3)
m.rename("rp6_pago_mi").reset_index().to_csv(INSUMOS / "emendas_rp6_pagas_mensal.csv", index=False)
print(m.groupby(level=0).sum().round(0))
