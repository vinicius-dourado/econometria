"""Passo 1: uma linha por emenda ao orçamento, 2002-2020, com a marca de "singular" e a execução da linha.

Fonte: bases Access "Execução da LOA e de Emendas" da Câmara (Conof), lidas pelas funções da pasta 03.
As de 2018 a 2020 existem no mesmo servidor, embora a página da Câmara não as liste. A de 2021 é uma foto de
outubro e a de 2022 em diante não existe. Precisa de mdbtools e 7z (apt-get install mdbtools p7zip-full). As bases (~3 GB) ficam em ../03-.../dados/camara/.

Emenda singular (Graton et al., seção 5): emenda individual que é a única na sua funcional programática.
Aqui a chave da linha é unidade orçamentária + função.subfunção.programa.ação.subtítulo.
A base de 2003 é uma foto de abril: entra no 1º estágio (que só usa a lista de emendas), mas não no 2º.
Saída: dados/emendas_2002_2020.parquet
"""
import glob
import importlib.util
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from comum import DADOS, PASTA

COD03 = PASTA.parent / "03-indice-custo-governo" / "codigo"


def modulo_03():
    sys.path.insert(0, str(COD03))
    guardado = sys.modules.pop("comum", None)          # a pasta 03 tem o próprio comum.py
    spec = importlib.util.spec_from_file_location("p00", COD03 / "00_emendas_camara.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.path.remove(str(COD03))
    if guardado:
        sys.modules["comum"] = guardado
    return m


RPG = {a: f"https://www.camara.gov.br/internet/orcament/bd/exe{a}mdb_RPG.{x}" for a, x in
       {2018: "EXE", 2019: "EXE", 2020: "exe"}.items()}


def baixar_novas(p, a):
    """2018-2020: o arquivo autoextraível é aberto com o 7z, sem executar nada."""
    pasta = f"{p.BASE}/x{a}"
    if glob.glob(f"{pasta}/*.mdb"):
        return
    os.makedirs(pasta, exist_ok=True)
    urllib.request.urlretrieve(RPG[a], f"{p.BASE}/exe{a}.bin")
    subprocess.run(["7z", "x", "-y", f"-o{pasta}", f"{p.BASE}/exe{a}.bin"], check=True, capture_output=True)


def um_ano(a):
    p = modulo_03()
    baixar_novas(p, a) if a in RPG else p.baixar(a)
    K, tab, num = p.K, p.tab, p.num
    f = p.arq(a)
    ts = p.tabelas(f)
    e = tab(f, "TAB_EMENDA")
    col = [c for c in ["SALDO", "SALDO_ACREC", "VAL_FINAL"] if c in e][0]
    e["valor"] = num(e[col])
    e = e.rename(columns={"COD_UNID_ORCA": "UO", "COD_FUNCAO": "FUN", "COD_SUBFUNCAO": "SUB", "COD_PROGRAMA": "PROG",
                          "COD_ACAO": "ACAO", "COD_PROJ_ATIV": "ACAO", "COD_SUBTITULO": "SUBT"})
    for k in K + ["COD_AUTOR"]:
        e[k] = e[k].str.strip()
    e = e[["COD_AUTOR"] + K + ["valor"]]
    # autor: tipo, nome, partido e UF
    # (só as colunas necessárias: a tabela de autores tem colunas de senha, que não são lidas)
    ta = [t for t in ["ORZARE_AUTOR", "TAB_AUTOR", "ORCAMENTO_AUTOR"] if t in ts][0]
    au = tab(f, ta, lambda c: c in {"COD_AUTOR", "COD_TIPO_AUTOR", "NOM_AUTOR", "SGL_PARTIDO", "SGL_UF",
                                    "COD_PARTIDO", "COD_LOCALIDADE"})
    if "SGL_UF" not in au:
        loc = tab(f, [t for t in ["ORZARE_LOCALIDADE", "OR2004LEI_LOCALIDADE", "TabLocalizacao"] if t in ts][0]).drop_duplicates("COD_LOCALIDADE")
        au = au.merge(loc[["COD_LOCALIDADE", "SGL_UF"]], on="COD_LOCALIDADE", how="left")
    if "SGL_PARTIDO" not in au:
        pt = [t for t in ["ORZARE_PARTIDO", "OR2007_PARTIDO"] if t in ts]
        x = tab(f, pt[0]).drop_duplicates("COD_PARTIDO") if pt else pd.DataFrame({"COD_PARTIDO": [], "SGL_PARTIDO": []})
        au = au.merge(x[["COD_PARTIDO", "SGL_PARTIDO"]], on="COD_PARTIDO", how="left")
    au = au.drop_duplicates("COD_AUTOR")[["COD_AUTOR", "COD_TIPO_AUTOR", "NOM_AUTOR", "SGL_PARTIDO", "SGL_UF"]]
    au["COD_AUTOR"] = au.COD_AUTOR.str.strip()
    e = e.merge(au, on="COD_AUTOR", how="left")
    # nome do subtítulo ("No Município de ...") e tipo da localidade
    st = [t for t in ["ORZARE_SUBTITULO", "OR2004LEI_SUBTITULO", "OR_EXEC_VIW_SUBTITULO", "TabSubtitulo",
                      "ORLEI_SUBPROJETO_SUBATIVIDADE"] if t in ts][0]
    s = tab(f, st).rename(columns={"COD_PROJ_ATIV": "ACAO", "COD_ACAO": "ACAO", "COD_SUBTITULO": "SUBT",
                                   "NOM_SUBTITULO": "nome", "NOM_SUBTITULO_COMPLEMENTO": "nome"})
    s = s.assign(ACAO=s.ACAO.str.strip(), SUBT=s.SUBT.str.strip()).drop_duplicates(["ACAO", "SUBT"], keep="last")
    s["cod_loc"] = s["COD_LOCALIDADE"] if "COD_LOCALIDADE" in s else None
    e = e.merge(s[["ACAO", "SUBT", "nome", "cod_loc"]], on=["ACAO", "SUBT"], how="left")
    # execução da linha inteira
    if a != 2003:
        ex = p.execucao(a)
        e = e.merge(ex[K + ["dot", "aut", "emp", "liq", "pago"]], on=K, how="left", indicator="_ex")
        e["tem_execucao"] = e.pop("_ex").eq("both")
    e.insert(0, "ano", a)
    return e


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        d = pd.concat(pool.map(um_ano, range(2002, 2021)), ignore_index=True)
    d["individual"] = d.COD_TIPO_AUTOR.isin(["01", "02"]) | (
        d.COD_TIPO_AUTOR.isna() & d.COD_AUTOR.str[0].isin(["1", "2"]))
    d["funcional"] = d[["FUN", "SUB", "PROG", "ACAO", "SUBT"]].agg(".".join, axis=1)
    d["n_na_linha"] = d.groupby(["ano", "UO", "funcional"]).valor.transform("size")
    d["n_na_funcional"] = d.groupby(["ano", "funcional"]).valor.transform("size")
    d["singular"] = d.individual & d.n_na_linha.eq(1)
    d.to_parquet(DADOS / "emendas_2002_2020.parquet", index=False)
    print(d.groupby("ano").agg(emendas=("valor", "size"), individuais=("individual", "sum"), singulares=("singular", "sum"),
                               funcional_unica=("n_na_funcional", lambda s: (s == 1).sum()), nome=("nome", lambda s: s.notna().mean()),
                               exec=("tem_execucao", "mean"), uf=("SGL_UF", lambda s: s.notna().mean()), part=("SGL_PARTIDO", lambda s: s.notna().mean())).round(3).to_string())
