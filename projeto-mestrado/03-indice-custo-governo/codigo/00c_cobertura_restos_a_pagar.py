"""Passo 0c: quanto das emendas individuais de cada ano é pago no ano e nos restos a pagar seguintes.

Para cada ano t, segue as linhas do orçamento (unidade, funcional, ação, subtítulo) que receberam
emendas individuais em t e soma:
  - o pago no próprio ano t (base t);
  - os restos a pagar pagos em t+1 e em t+2 nessas mesmas linhas.

Onde estão os restos a pagar de cada ano de pagamento P (conferido pelos totais inscritos e pela
data dos dados de cada base): a base de 2002 traz os RP pagos em 2003; a de 2004, os de 2005; as de
2005 a 2008 e 2010 a 2012 trazem os do ano seguinte (linhas com Ano = t+1); a de 2009, os de 2010; e de
2013 em diante cada base traz os RP pagos no próprio ano. Faltam os pagos em 2004 (precisaria da base de
dezembro de 2003, que não existe mais) e os pagos em 2018 em diante (bases ainda não baixadas).

"Linha exata" = linha criada inteira por uma única emenda de um único autor (emenda >= 99% da dotação
inicial). Nela o executado da linha é o executado da emenda, sem aproximação. Para os RP de t+2 só entram
linhas que não tiveram dotação em t+1 (senão o RP poderia ser de uma emenda de t+1 na mesma linha).

Rodar de dentro de codigo/: python 00c_cobertura_restos_a_pagar.py
Saídas: insumos/emendas_cobertura_rp_por_ano.csv (R$ milhões nominais) e
dados/emendas_linhas_rp.parquet (uma linha por programação com emenda).
"""
import importlib.util
import os

import numpy as np
import pandas as pd

from comum import DADOS, INSUMOS

spec = importlib.util.spec_from_file_location("p00", os.path.join(os.path.dirname(__file__), "00_emendas_camara.py"))
p00 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p00)
K, tab, num, arq, tabelas = p00.K, p00.tab, p00.num, p00.arq, p00.tabelas

# ano de pagamento dos RP -> base que traz esses RP
BASE_DO_RP = {2003: 2002, 2005: 2004, 2006: 2005, 2007: 2006, 2008: 2007, 2009: 2008, 2010: 2009,
              2011: 2010, 2012: 2011, 2013: 2013, 2014: 2014, 2015: 2015, 2016: 2016, 2017: 2017}
ANOS = [2002] + list(range(2004, 2017))


def emendas_linhas(a):
    """Emendas individuais por linha: valor, número de autores e um autor (o de maior valor)."""
    f = arq(a)
    e = tab(f, "TAB_EMENDA")
    if "COD_TIPO_AUTOR" not in e:
        fonte = [t for t in ["ORZARE_AUTOR", "TAB_AUTOR", "ORCAMENTO_AUTOR"] if t in tabelas(f)]
        if fonte:
            e = e.merge(tab(f, fonte[0], ["COD_AUTOR", "COD_TIPO_AUTOR"]).drop_duplicates("COD_AUTOR"), on="COD_AUTOR", how="left")
        else:
            e["COD_TIPO_AUTOR"] = None
    e["COD_TIPO_AUTOR"] = e.COD_TIPO_AUTOR.astype(object)
    sem = e.COD_TIPO_AUTOR.isna()
    e.loc[sem, "COD_TIPO_AUTOR"] = e.loc[sem, "COD_AUTOR"].str[0].map({"1": "01", "2": "02"})
    col = [c for c in ["SALDO", "SALDO_ACREC", "VAL_FINAL"] if c in e][0]
    e["val"] = num(e[col])
    e = e.rename(columns={"COD_UNID_ORCA": "UO", "COD_FUNCAO": "FUN", "COD_SUBFUNCAO": "SUB", "COD_PROGRAMA": "PROG",
                          "COD_ACAO": "ACAO", "COD_PROJ_ATIV": "ACAO", "COD_SUBTITULO": "SUBT"})
    for k in K:
        e[k] = e[k].str.strip()
    ind = e[e.COD_TIPO_AUTOR.isin(["01", "02"]) & (e.val > 0)]
    return ind.sort_values("val").groupby(K).agg(emenda=("val", "sum"), n_autores=("COD_AUTOR", "nunique"),
                                                  autor=("COD_AUTOR", "last"))


def rp_pagos(base, ano_pag):
    """RP pagos no ano ano_pag, por linha, a partir da base que os traz."""
    if base in p00.ANTIGAS:
        f = arq(base)
        tc, tv, _ = p00.ANTIGAS[base]
        cab = tab(f, tc).rename(columns={"COD_UNID_ORCA": "UO", "COD_FUNCAO": "FUN", "COD_SUBFUNCAO": "SUB",
                                         "COD_PROGRAMA": "PROG", "COD_PROJ_ATIV": "ACAO", "COD_ACAO": "ACAO",
                                         "COD_SUBTITULO": "SUBT"})
        for k in K:
            cab[k] = cab[k].str.strip()
        v = tab(f, tv, ["COD_DESPESA", "COD_LANCAMENTO", "VAL_DESPESA"])
        v = v[v.COD_LANCAMENTO.str.strip().isin(["650", "672"])]
        v["rp"] = num(v.VAL_DESPESA)
        m = cab[["COD_DESPESA"] + K].merge(v[["COD_DESPESA", "rp"]], on="COD_DESPESA")
        return m.groupby(K).rp.sum()
    f = arq(base)
    t = [x for x in tabelas(f) if x in ("EXECUÇÃO", f"EXECUÇÃO_{base}")][0]
    d = tab(f, t).rename(columns={"UO__Cod_": "UO", "Funcão__Cod_": "FUN", "Subfuncão__Cod_": "SUB",
                                  "Programa__Cod_": "PROG", "Acão__Cod_": "ACAO", "Subtítulo__Cod_": "SUBT"})
    for k in K:
        d[k] = d[k].str.strip()
    cols = [c for c in d.columns if c in ("RP Proc Pago", "RP Não-Proc Pago")]
    d["rp"] = sum(num(d[c]) for c in cols)
    return d.groupby(K).rp.sum()


if __name__ == "__main__":
    exe, rps = {}, {}
    for a in sorted(set(ANOS) | {a + 1 for a in ANOS}):
        if a <= 2017 and a != 2003:
            exe[a] = p00.execucao(a).set_index(K)
    for p, b in BASE_DO_RP.items():
        rps[p] = rp_pagos(b, p)
        print("RP pagos em", p, "(base", b, "):", round(rps[p].sum() / 1e9, 1), "bi")
    linhas, res = [], []
    for t in ANOS:
        em = emendas_linhas(t)
        m = em.join(exe[t][["dot", "emp", "pago"]], how="left").fillna({"dot": 0, "emp": 0, "pago": 0})
        m["fatia"] = np.where(m["dot"] > 0, np.minimum(1, m.emenda / m["dot"].where(m["dot"] > 0)), 1.0)
        m["exata"] = (m.emenda >= 0.99 * m["dot"]) & (m.n_autores == 1)
        m["rp_t1"] = rps[t + 1].reindex(m.index).fillna(0).to_numpy() if t + 1 in rps else np.nan
        m["rp_t2"] = rps[t + 2].reindex(m.index).fillna(0).to_numpy() if t + 2 in rps else np.nan
        dot_seg = exe[t + 1]["dot"].reindex(m.index).fillna(0) if t + 1 in exe else pd.Series(0, index=m.index)
        m["linha_reusada_t1"] = (dot_seg > 0).to_numpy()
        m["ano"] = t
        linhas.append(m.reset_index())
        x = m[m.exata]
        x2 = x[~x.linha_reusada_t1]
        tot = x.emenda.sum()
        r = {"ano": t, "linhas_com_emenda": len(m), "linhas_exatas": len(x),
             "aprovado_total": m.emenda.sum() / 1e6, "aprovado_exatas": tot / 1e6,
             "pct_valor_exatas": 100 * tot / m.emenda.sum(),
             "pago_no_ano_pct": 100 * x.pago.sum() / tot,
             "rp_pago_t1_pct": 100 * x.rp_t1.sum() / tot if t + 1 in rps else np.nan,
             "rp_pago_t2_pct": 100 * x2.rp_t2.sum() / x2.emenda.sum() if t + 2 in rps else np.nan,
             "empenhado_pct": 100 * x.emp.sum() / tot}
        r["pago_ate_t1_pct"] = r["pago_no_ano_pct"] + (r["rp_pago_t1_pct"] if t + 1 in rps else np.nan)
        pago_tot = x.pago + x.rp_t1.fillna(0)
        r["linhas_nada_pago_ate_t1_pct"] = 100 * (pago_tot <= 0).mean() if t + 1 in rps else np.nan
        res.append(r)
        print({k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()})
    out = pd.DataFrame(res).round(1)
    out.to_csv(INSUMOS / "emendas_cobertura_rp_por_ano.csv", index=False)
    pd.concat(linhas).to_parquet(DADOS / "emendas_linhas_rp.parquet", index=False)
    print(out.to_string(index=False))
