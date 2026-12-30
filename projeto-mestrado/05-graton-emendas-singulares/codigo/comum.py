"""Caminhos e pequenas funções usadas por todos os passos da pasta 05."""
import os
import re
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1]
DADOS, INSUMOS, RESULTADOS = PASTA / "dados", PASTA / "insumos", PASTA / "resultados"
CHAMBER = Path(os.environ.get("CHAMBER_DIR", PASTA.parents[2] / "chamberofdeputiesBrazil"))

# siglas que mudaram de nome: tudo vai para um nome só, para o partido ser o mesmo nas três fontes
LINHAGEM = {"PMDB": "MDB", "PFL": "DEM", "PPB": "PP", "PR": "PL", "PRB": "REPUBLICANOS", "REP": "REPUBLICANOS",
            "PPS": "CIDADANIA", "PTN": "PODE", "PODEMOS": "PODE", "PTDOB": "AVANTE", "PC DO B": "PCDOB",
            "SD": "SOLIDARIEDADE", "SDD": "SOLIDARIEDADE", "PEN": "PATRIOTA", "PATRI": "PATRIOTA"}
# esquerda: classificação usual (Tarouco e Madeira 2013; Maciel et al. 2018); PSB e PDT entram
ESQUERDA = {"PT", "PCDOB", "PSB", "PDT", "PSOL", "PSTU", "PCO", "PCB", "REDE", "PV"}
ESQUERDA_ESTRITA = {"PT", "PCDOB", "PSOL", "PSTU", "PCO", "PCB"}


def sigla(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip().upper()
    return LINHAGEM.get(s, s)


def nome_limpo(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^A-Z ]", " ", s)
    s = re.sub(r"\b(DR|DRA|DEP|DEPUTADO|DEPUTADA|PROF|PROFESSOR|PROFESSORA|DE|DA|DO|DOS|DAS|E)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def legislatura(ano):
    """Legislatura que votou o orçamento em execução: a mesma divisão da Tabela 2 do artigo."""
    return 51 if ano <= 2002 else 52 if ano <= 2006 else 53 if ano <= 2010 else 54 if ano <= 2014 else 55 if ano <= 2018 else 56


def br(x, casas=3):
    if x is None or x != x:
        return "n/d"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
