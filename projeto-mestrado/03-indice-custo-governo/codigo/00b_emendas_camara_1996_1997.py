"""Emendas individuais de 1996 e 1997 nas bases antigas da Câmara (Conof).

Achado em 30/12/2026: a página da Consultoria de Orçamento só lista bases a partir de 2002 e o
link do bloco 1995-2001 dá 404, mas os arquivos de 1996 e 1997 continuam no servidor:
www.camara.gov.br/internet/orcament/bd/exe96mdb.EXE e exe97mdb.EXE (1995 e 1998-2001: 404).

Estrutura antiga: TabEmenda liga cada emenda à linha do orçamento (IdRubrica); TabValores traz
os valores por conta (210 dotação inicial, 410 empenhos a liquidar, 420 liquidados) e
"TabValores RP" os restos a pagar (610 inscritos, 650 pagos, 660 a pagar). Não existe conta de
"pago" no ano (510) nessa época. A parte das emendas na execução segue a mesma regra do passo 00:
fatia = min(1, emendas individuais da linha / dotação inicial), aplicada ao executado da linha.

Os .EXE são zips autoextraíveis: só descompactamos (nunca executamos). Saída:
insumos/emendas_individuais_camara_1996_1997.csv (R$ milhões nominais).
Rodar a partir da pasta 03-indice-custo-governo.
"""
import glob
import io
import os
import subprocess
import urllib.request
import zipfile

import pandas as pd

os.environ["LC_ALL"] = "C.UTF-8"
BASE = "dados/camara"
URL = "https://www.camara.gov.br/internet/orcament/bd/exe{:02d}mdb.EXE"


def baixar(ano):
    pasta = f"{BASE}/x{ano}"
    if glob.glob(f"{pasta}/*.mdb"):
        return
    os.makedirs(pasta, exist_ok=True)
    destino = f"{BASE}/exe{ano % 100:02d}mdb.EXE"
    if not os.path.exists(destino):
        urllib.request.urlretrieve(URL.format(ano % 100), destino)
    with zipfile.ZipFile(destino) as z:
        z.extractall(pasta)


def tab(f, t):
    out = subprocess.run(["mdb-export", f, t], capture_output=True, env=os.environ).stdout
    return pd.read_csv(io.BytesIO(out), dtype=str)


def num(s):
    return pd.to_numeric(s, errors="coerce").fillna(0)


def contas(df):
    df["x"] = num(df.Valor)
    return df.pivot_table(index="IdRubrica", columns="CodConta", values="x", aggfunc="sum").fillna(0)


linhas = []
for ano in (1996, 1997):
    baixar(ano)
    f = glob.glob(f"{BASE}/x{ano}/*.mdb")[0]
    e = tab(f, "TabEmenda")
    e["v"] = num(e.Saldo)
    ind = e[e["Tipo Emenda"].str.strip() == "I"]
    p, q = contas(tab(f, "TabValores")), contas(tab(f, "TabValores RP"))
    g = lambda P, *cs: sum(P[c] for c in cs if c in P.columns)
    w = pd.DataFrame({"dotacao": g(p, "210"), "emp": g(p, "410", "420"), "liq": g(p, "420")})
    w = w.join(pd.DataFrame({"rp_insc": g(q, "610"), "rp_pago": g(q, "650")}), how="outer").fillna(0)
    m = ind.groupby("IdRubrica").agg(v=("v", "sum"), n=("CoAutor", "nunique")).join(w, how="left").fillna(0)
    m["fatia"] = (m.v / m.dotacao.where(m.dotacao > 0)).clip(upper=1).fillna(0)
    exata = (m.v / m.dotacao.where(m.dotacao > 0) >= 0.99) & (m.n == 1)
    linhas.append({
        "ano": ano,
        "n_emendas": len(ind),
        "emendas_na_lei": m.v.sum() / 1e6,
        "empenhado": (m.emp * m.fatia).sum() / 1e6,
        "liquidado": (m.liq * m.fatia).sum() / 1e6,
        "rp_inscritos_tabela_rp": (m.rp_insc * m.fatia).sum() / 1e6,
        "rp_pagos_tabela_rp": (m.rp_pago * m.fatia).sum() / 1e6,
        "pct_valor_em_linhas_exatas": 100 * m.loc[exata, "v"].sum() / m.v.sum(),
    })

out = pd.DataFrame(linhas).round(1)
out.to_csv("insumos/emendas_individuais_camara_1996_1997.csv", index=False)
print(out.to_string(index=False))
