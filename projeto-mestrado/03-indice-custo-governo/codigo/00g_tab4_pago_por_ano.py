"""Passo 00g: reproduz a Tabela 4 do Orçamento em Discussão nº 16 (Senado, 2015):
% do autorizado das emendas individuais pago em cada ano (no ano da lei + restos a pagar).

Numerador: SIGA Brasil (Painel Especialista), Ano do Empenho (= ano da lei) x Ano SIAFI
(= ano do pagamento) x UO x funcional, métricas Pago (R$) e RP Pago (R$), só nas linhas
exclusivas de emenda (emendas >= 99% da dotação, bases da Câmara). Exportado em 30/12/2026.
Denominador: dotação autorizada das mesmas linhas (bases da Câmara), em R$ nominais.
O SIGA começa em 2010: os pagamentos feitos em 2008 e 2009 não entram.
"""
import pandas as pd
from pathlib import Path

B = Path(__file__).resolve().parents[1]
s = pd.read_csv(B / "insumos/siga/pago_rp_por_ano_lei_siga_2010_2014.csv")
s = s[s.grupo == "exc"]
pago = (s.pago_mi + s.rp_pago_mi).groupby([s.ano_lei, s.ano_pagamento]).sum()

d = pd.read_parquet(B / "dados/emendas_linhas_rp.parquet")
d = d[d.emenda >= 0.99 * d["dot"]]
aut = d.groupby("ano")["dot"].sum() / 1e6

tab4 = {  # Senado OD16, Tabela 4 (% do autorizado)
    2008: {2008: 8.10, 2009: 22.99, 2010: 10.87, 2011: 4.25, 2012: 1.83, 2013: 1.04},
    2009: {2009: 3.31, 2010: 13.29, 2011: 13.58, 2012: 9.19, 2013: 2.88},
    2010: {2010: 3.44, 2011: 12.10, 2012: 12.34, 2013: 4.21},
    2011: {2011: 1.12, 2012: 12.77, 2013: 10.51},
    2012: {2012: 3.44, 2013: 13.33},
    2013: {2013: 1.65},
}
aut_tab4 = {2008: 3664.70, 2009: 5543.26, 2010: 6526.91, 2011: 6397.19, 2012: 8398.05, 2013: 8453.50}

linhas = []
for L, cols in tab4.items():
    for Y, v in cols.items():
        p = pago.get((L, Y))
        linhas.append(dict(ano_lei=L, ano_pagamento=Y, autorizado_nosso=round(aut[L], 1),
                           autorizado_tab4=aut_tab4[L], pct_tab4=v,
                           pct_nosso=None if p is None else round(100 * p / aut[L], 2)))
c = pd.DataFrame(linhas)
c["dif_pp"] = (c.pct_nosso - c.pct_tab4).round(2)
c.to_csv(B / "insumos/siga/comparacao_tab4_od16.csv", index=False)
print(c.to_string(index=False))
