"""Passo 6: as emendas singulares representam as demais? Só dá para testar de 2015 em diante.

Desde 2015 o SIGA registra a execução de cada emenda (gold do emendas-parlamentares), então dá para comparar
o empenhado das singulares com o das plurais, que antes ficava escondido na linha. Precisa de GCS_SA_KEY_JSON.
Saída: resultados/tab7_singulares_x_plurais.md
"""
import importlib.util
import sys

from comum import PASTA, RESULTADOS, br

spec = importlib.util.spec_from_file_location("c01", PASTA.parent / "01-experimentos-caps-02-03/codigo/comum.py")
c01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c01)
g = c01.gold("emendas/dim_emenda")
g["singular"] = g.groupby(["ano", "uo", "funcional"]).valor_autorizado.transform("size").eq(1)
g = g[g.tipo.eq("individual") & g.autor_tipo.str.contains("DEPUTAD") & g.valor_autorizado.gt(0) & g.ano.between(2015, 2025)]
g["tx"] = (g.valor_empenhado / g.valor_autorizado).clip(0, 1)
L = ["### Tabela 7: empenhado em % do autorizado, emendas de deputados, singulares e plurais (gold/SIGA)", "",
     "| Ano | Singulares | Plurais | Diferença (p.p.) | Singulares (% das emendas) |", "|---|---|---|---|---|"]
for a, x in g.groupby("ano"):
    s, p = x[x.singular], x[~x.singular]
    ts, tp = (100 * k.valor_empenhado.sum() / k.valor_autorizado.sum() for k in (s, p))
    L.append(f"| {a} | {br(ts,1)} | {br(tp,1)} | {br(ts-tp,1)} | {br(100*x.singular.mean(),1)} |")
(RESULTADOS / "tab7_singulares_x_plurais.md").write_text("\n".join(L) + "\n")
print("\n".join(L))

# ------------------------------------------------------------------ o prêmio político com todas as emendas, 2015-2020
import numpy as np
import pandas as pd

from comum import INSUMOS

b = c01.gold("emendas/ponte_autor_ano")
b["autor_cod"], g["autor_cod"] = b.autor_cod.astype(str), g.autor_cod.astype(str)
b["dep"] = pd.to_numeric(b.deputado_id, errors="coerce")
g = g.merge(b.dropna(subset=["dep"])[["autor_cod", "ano", "dep"]].drop_duplicates(["autor_cod", "ano"]), on=["autor_cod", "ano"])
P = pd.read_csv(INSUMOS / "painel_deputado_ano.csv")
L2 = ["### Tabela 9: prêmio político no empenho, 2015-2020, por três medidas (p.p.)", "",
      "| Ano | Votos: linhas exatas (nosso método) | Votos: singulares, gold | Votos: todas as emendas, gold | Coligação: linhas exatas | Coligação: todas, gold |", "|---|---|---|---|---|---|"]


def premio(x, col):
    x = x.dropna(subset=["tx", col])
    return br(100 * np.polyfit(x[col], x.tx, 1)[0], 1)


for a in range(2015, 2021):
    pa = P[P.ano.eq(a)]
    ex = pa[pa.valor_e > 0].assign(tx=lambda k: (k.emp_e / k.valor_e).clip(0, 1))
    gs = {}
    for n, x in (("s", g[g.ano.eq(a) & g.singular]), ("t", g[g.ano.eq(a)])):
        y = x.groupby("dep")[["valor_empenhado", "valor_autorizado"]].sum()
        gs[n] = pa.merge((y.valor_empenhado / y.valor_autorizado).clip(0, 1).rename("tx"), left_on="deputado_id", right_index=True)
    c = [premio(ex, "coligacao"), premio(gs["t"], "coligacao")] if a <= 2018 else ["n/d", "n/d"]
    L2.append(f"| {a} | {premio(ex, 'apoio_t1')} | {premio(gs['s'], 'apoio_t1')} | {premio(gs['t'], 'apoio_t1')} | {c[0]} | {c[1]} |")
(RESULTADOS / "tab9_premio_gold.md").write_text("\n".join(L2) + "\n")
print("\n" + "\n".join(L2))
