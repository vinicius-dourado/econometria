"""Passo 0 (opcional): emendas individuais por ano nas bases de execução da Câmara, 2002-2017.

A Consultoria de Orçamento da Câmara (Conof) publica, para cada ano, um banco Access com a execução da LOA no
fim do ano (fonte: Siafi) e a lista das emendas aprovadas, com o autor e a programação (unidade, funcional,
ação e subtítulo) que cada uma alterou. Página: https://www2.camara.leg.br/orcamento-da-uniao/
consultas-e-relatorios-de-execucao/execucao-da-loa-e-de-emendas

Como a execução vem por programação, e não por emenda, cada programação recebe a parte das emendas
individuais (deputados e senadores) na dotação inicial dela (no máximo 100%), e essa parte da execução é
contada como emenda. Os restos a pagar pagos no ano usam a maior parte das emendas na mesma programação nos
três anos anteriores. É o mesmo critério das consultas da Conof, aproximado: confere com o Boletim de Emendas
Parlamentares de 2015 (empenho 2012-2014 dentro de 10%; restos a pagar 2013-2014 dentro de 11%).

Limites: 2003 só existe como foto de abril (a execução do ano fica de fora); não há bancos de 1995-2001, então
os restos a pagar de 2002-2004 ficam subestimados. Os bancos não têm valores mês a mês.

Precisa do mdbtools (apt-get install mdbtools) e de uns 200 MB. Os bancos baixados ficam em dados/camara/
(fora do Git; eles trazem também tabelas de autores com colunas de senha, que não são lidas nem guardadas).
Saída: insumos/emendas_individuais_camara_anual.csv (R$ milhões nominais).
"""
import glob
import io
import os
import re
import subprocess
import urllib.request
import zipfile

import numpy as np
import pandas as pd

from comum import DADOS, INSUMOS

os.environ["LC_ALL"] = "C.UTF-8"
BASE = str(DADOS / "camara")
URLS = {
    2002: "https://www.camara.gov.br/internet/orcament/bd/exe02mdb.EXE",
    2003: "https://www.camara.leg.br/internet/comissao/index/mista/orca/orcamento/OR2003/exe03mdb-ACCESS2000.exe",
    2004: "https://www.camara.gov.br/internet/orcament/bd/exe04mdb.exe",
    2005: "https://www.camara.gov.br/internet/orcament/bd/exe05mdb.exe",
    2006: "https://www.camara.gov.br/internet/orcament/bd/exe06mdb.EXE",
    2007: "https://www.camara.gov.br/internet/orcament/bd/exe07mdb.EXE",
    2008: "https://www.camara.gov.br/internet/orcament/bd/exe08mdb.EXE",
    2009: "https://www.camara.gov.br/internet/orcament/bd/exe09mdb.EXE",
    2010: "https://www.camara.gov.br/internet/orcament/bd/exe2010mdb.EXE",
    2011: "https://www.camara.gov.br/internet/orcament/bd/exe2011mdb.EXE",
    2012: "https://www.camara.gov.br/internet/orcament/bd/exe2012mdb.EXE",
    2013: "https://www.camara.gov.br/internet/orcament/bd/exe2013mdb_RPG.EXE",
    2014: "https://www.camara.gov.br/internet/orcament/bd/exe2014mdb_RPG.EXE",
    2015: "https://www.camara.gov.br/internet/orcament/bd/exe2015mdb_RPG.EXE",
    2016: "https://www.camara.gov.br/internet/orcament/bd/exe2016mdb_RPG.EXE",
    2017: "https://www.camara.gov.br/internet/orcament/bd/exe2017mdb_RPG.EXE",
}


def baixar(a):
    """Baixa o arquivo autoextraível (.EXE) e abre como zip, sem executar nada."""
    pasta = f"{BASE}/x{a}"
    if glob.glob(f"{pasta}/*.mdb"):
        return
    os.makedirs(pasta, exist_ok=True)
    destino = f"{BASE}/exe{a}.bin"
    urllib.request.urlretrieve(URLS[a], destino)
    with zipfile.ZipFile(destino) as z:
        for nome in z.namelist():
            if nome.lower().endswith(".mdb"):
                z.extract(nome, pasta)


def arq(a):
    fs=sorted(glob.glob(f"{BASE}/x{a}/*.mdb"))
    if a==2015: return f"{BASE}/x2015/EXEC_2015_RPG.mdb"
    return fs[0]
def tab(f,t,cols=None):
    out=subprocess.run(["mdb-export",f,t],capture_output=True,env=os.environ).stdout
    d=pd.read_csv(io.BytesIO(out),dtype=str,usecols=cols)
    return d
def tabelas(f):
    return subprocess.run(["mdb-tables","-1",f],capture_output=True,text=True,env=os.environ).stdout.splitlines()
def num(s): return pd.to_numeric(s,errors="coerce").fillna(0)
K=["UO","FUN","SUB","PROG","ACAO","SUBT"]
ANTIGAS={2002:("EXEC_CABDESPESA","EXEC_VALORIZACAO_DESPESA","210"),2003:("EXEC_CABDESPESA","EXEC_VALORIZACAO_DESPESA","210"),
        2004:("OR2004LEI_DESPESA","OR2004LEI_EXECUCAO_DESPESA","200")}
def execucao_antiga(a):
    f=arq(a); tc,tv,cdot=ANTIGAS[a]
    cab=tab(f,tc).rename(columns={"COD_UNID_ORCA":"UO","COD_FUNCAO":"FUN","COD_SUBFUNCAO":"SUB","COD_PROGRAMA":"PROG","COD_PROJ_ATIV":"ACAO","COD_ACAO":"ACAO","COD_SUBTITULO":"SUBT"})
    for k in K: cab[k]=cab[k].str.strip()
    v=tab(f,tv,["COD_DESPESA","COD_LANCAMENTO","VAL_DESPESA"]); v["x"]=num(v.VAL_DESPESA)
    p=v.pivot_table(index="COD_DESPESA",columns="COD_LANCAMENTO",values="x",aggfunc="sum").fillna(0)
    g=lambda *cs: sum(p[c] for c in cs if c in p) if any(c in p for c in cs) else 0
    w=pd.DataFrame({"dot":g(cdot),"aut":g(cdot,"220","230","240","270"),"emp":(g("420") if a==2004 else g("410","420")),"liq":g("420"),"pago":g("510"),"rp_pago":g("650","672")},index=p.index).reset_index()
    m=cab[["COD_DESPESA"]+K].merge(w,on="COD_DESPESA")
    return m.groupby(K,as_index=False)[["dot","aut","emp","liq","pago","rp_pago"]].sum()
def execucao(a):
    if a in ANTIGAS: return execucao_antiga(a)
    f=arq(a); t=[x for x in tabelas(f) if x in ("EXECUÇÃO",f"EXECUÇÃO_{a}")][0]
    d=tab(f,t)
    d=d.rename(columns={"UO__Cod_":"UO","Funcão__Cod_":"FUN","Subfuncão__Cod_":"SUB","Programa__Cod_":"PROG","Acão__Cod_":"ACAO","Subtítulo__Cod_":"SUBT"})
    rp=[c for c in d.columns if re.fullmatch(r"RP (Não-)?Proc Pago",c)]
    v=pd.DataFrame({k:d[k].str.strip() for k in K})
    v["ano_linha"]=d["Ano"]
    for nome,col in [("dot","Dotacão_Inicial"),("aut","Autorizado"),("emp","Empenhado"),("liq","Liquidado__Favorecido_"),("pago","Pago")]:
        v[nome]=num(d[col])
    v["rp_pago"]=sum(num(d[c]) for c in rp)
    return v.groupby(K,as_index=False)[["dot","aut","emp","liq","pago","rp_pago"]].sum()
def emendas(a):
    f=arq(a)
    e=tab(f,"TAB_EMENDA")
    if "COD_TIPO_AUTOR" not in e:
        ts=tabelas(f); fonte=[t for t in ["ORZARE_AUTOR","TAB_AUTOR","ORCAMENTO_AUTOR"] if t in ts]
        if fonte:
            au=tab(f,fonte[0],["COD_AUTOR","COD_TIPO_AUTOR"]).drop_duplicates("COD_AUTOR")
            e=e.merge(au,on="COD_AUTOR",how="left")
        else:
            e["COD_TIPO_AUTOR"]=pd.Series([None]*len(e),dtype=object)
    e["COD_TIPO_AUTOR"]=e.COD_TIPO_AUTOR.astype(object); sem=e.COD_TIPO_AUTOR.isna()
    e.loc[sem,"COD_TIPO_AUTOR"]=e.loc[sem,"COD_AUTOR"].str[0].map({"1":"01","2":"02"})
    col=[c for c in ["SALDO","SALDO_ACREC","VAL_FINAL"] if c in e][0]
    val=num(e[col])
    e["val"]=val
    e=e.rename(columns={"COD_UNID_ORCA":"UO","COD_FUNCAO":"FUN","COD_SUBFUNCAO":"SUB","COD_PROGRAMA":"PROG","COD_ACAO":"ACAO","COD_PROJ_ATIV":"ACAO","COD_SUBTITULO":"SUBT"})
    for k in K: e[k]=e[k].str.strip()
    ind=e[e.COD_TIPO_AUTOR.isin(["01","02"])]
    return ind.groupby(K,as_index=False).val.sum().rename(columns={"val":"emenda_ind"}), len(ind), sem.mean()


if __name__ == "__main__":
    res, shares = [], {}
    for a in sorted(URLS):
        baixar(a)
        ex = execucao(a)
        em, n, _ = emendas(a)
        m = ex.merge(em, on=K, how="left").fillna({"emenda_ind": 0})
        m["sh"] = np.where(m["dot"] > 0, np.minimum(1, m.emenda_ind / m["dot"]), np.where(m.emenda_ind > 0, 1, 0))
        shares[a] = m[m.sh > 0][K + ["sh"]]
        r = {"ano": a, "n_emendas": n, "emendas_na_lei": em.emenda_ind.sum() / 1e6}
        for c in ["emp", "liq", "pago"]:
            r[c] = (m.sh * m[c]).sum() / 1e6
        ant = [shares[b] for b in range(a - 3, a) if b in shares]
        if ant:
            sh_ant = pd.concat(ant).groupby(K, as_index=False).sh.max()
            mm = ex.merge(sh_ant, on=K, how="left").fillna({"sh": 0})
            r["rp_pago"] = (mm.sh * mm.rp_pago).sum() / 1e6
        else:
            r["rp_pago"] = np.nan
        res.append(r)
        print(a, {k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()})
    out = pd.DataFrame(res).rename(columns={"emp": "empenhado", "liq": "liquidado", "pago": "pago_no_ano",
                                            "rp_pago": "restos_a_pagar_pagos"})
    out["observacao"] = ""
    out.loc[out.ano == 2003, "observacao"] = "banco de abril de 2003: execução do ano incompleta"
    out.loc[out.ano <= 2004, "observacao"] = out.loc[out.ano <= 2004, "observacao"].where(
        out.ano == 2003, "restos a pagar subestimados (sem bancos de 1999-2001)")
    out.round(1).to_csv(INSUMOS / "emendas_individuais_camara_anual.csv", index=False)
    print("Arquivo: insumos/emendas_individuais_camara_anual.csv")
