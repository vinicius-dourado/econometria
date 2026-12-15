"""Funções e constantes usadas por todos os passos desta pasta.

Duas fontes:
- votações nominais, orientação do governo e base (partidos com ministério, gabinetes do Ipea): repositório
  `chamberofdeputiesBrazil`. Clone-o ao lado deste repositório ou aponte a variável CHAMBER_DIR para ele;
- custo de governo: resultados/icg_mensal.csv da pasta 03-indice-custo-governo (já no repositório).
"""
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # salva figuras em arquivo, sem abrir janelas
import numpy as np
import pandas as pd

PASTA = Path(__file__).resolve().parent.parent
RESULTADOS = PASTA / "resultados"
DADOS = PASTA / "dados"
RESULTADOS.mkdir(exist_ok=True)
DADOS.mkdir(exist_ok=True)

CHAMBER = Path(os.environ.get("CHAMBER_DIR", PASTA.parents[2] / "chamberofdeputiesBrazil")).resolve()
ICG_CSV = PASTA.parent / "03-indice-custo-governo" / "resultados" / "icg_mensal.csv"
PAINEL = DADOS / "painel_deputado_mes.parquet"
CUSTO = DADOS / "custo_mensal.parquet"

# ------------------------------------------------------------------ escolhas (constantes nomeadas)
ORIENTACAO_PRINCIPAL = ("1_oficial", "2_bancada_governo")   # mesma convenção das pastas 01 e 02
MIN_VOTOS_MES = 5          # mínimo de votações no mês para calcular a taxa de apoio do deputado
LIMIAR_BASE = 0.5          # deputado "da base" no mês: partido com ministério em mais da metade das votações
PESOS_RAP = {"ministerios": 0.619, "gasto": 0.608, "emendas": 0.497}   # pesos do ICG (pasta 03)
ANOS_ELEICAO = {2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026}
MANDATOS = ["Lula 2", "Dilma 1", "Dilma 2", "Temer", "Bolsonaro", "Lula 3"]

# Componentes do custo, na forma usada nas regressões (logs onde o artigo usa log)
COMPONENTES = {
    "ministerios": "nº de ministérios",
    "ministerios_aliados": "ministérios de aliados",
    "log_gasto": "log do gasto sem Previdência (% PIB)",
    "log_emendas": "log das emendas individuais pagas",
    "log_emendas_disc": "log das emendas discricionárias",
}


def usar_chamber():
    """Deixa o pacote `analises` do chamberofdeputiesBrazil importável."""
    if not (CHAMBER / "analises").exists():
        sys.exit(f"Não achei o chamberofdeputiesBrazil em {CHAMBER}. Clone-o ou defina CHAMBER_DIR.")
    if str(CHAMBER) not in sys.path:
        sys.path.insert(0, str(CHAMBER))


def carregar_painel() -> pd.DataFrame:
    if not PAINEL.exists():
        sys.exit("Rode antes: python codigo/00_montar_painel.py")
    return pd.read_parquet(PAINEL)


def carregar_custo() -> pd.DataFrame:
    if not CUSTO.exists():
        sys.exit("Rode antes: python codigo/00_montar_painel.py")
    return pd.read_parquet(CUSTO)


def z(s: pd.Series) -> pd.Series:
    """Escore z: (x - média) / desvio-padrão. Uma unidade = um desvio-padrão da série."""
    return (s - s.mean()) / s.std()


def br(x: float, casas: int = 2) -> str:
    """Número com vírgula decimal, como se escreve no Brasil."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/d"
    texto = f"{x:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x: float, casas: int = 1) -> str:
    return br(100 * x, casas) + "%"


def titulo(t: str) -> None:
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def leia(texto: str) -> None:
    """Imprime a interpretação de um resultado, logo abaixo dele."""
    print("  -> " + texto)


def estrelas(p: float) -> str:
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def linha_coef(nome: str, b: float, ep: float, p: float, casas: int = 2) -> str:
    """Coeficiente, erro-padrão, IC de 95% e valor-p numa linha."""
    return (f"  {nome:40s} {br(b, casas):>8s}{estrelas(p):3s} (EP {br(ep, casas)}; "
            f"IC95 {br(b - 1.96 * ep, casas)} a {br(b + 1.96 * ep, casas)}; p = {br(p, 3)})")


def tabela_md(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join([df.index.name or ""] + [str(c) for c in df.columns]) + " |"
    sep = "|" + "---|" * (len(df.columns) + 1)
    linhas = [cab, sep]
    for i, r in df.iterrows():
        linhas.append("| " + " | ".join([str(i)] + [str(v) for v in r.values]) + " |")
    return "\n".join(linhas)


# ------------------------------------------------------------------ estimação
DOIS_SENTIDOS = {"CRV1": "deputado_id+mes"}   # erros-padrão agrupados por deputado E por mês


def base_analise(so_base: bool = True) -> pd.DataFrame:
    """Painel deputado × mês com pelo menos MIN_VOTOS_MES votações, já com o custo do mês."""
    d = carregar_painel()
    d = d[d.n_votos >= MIN_VOTOS_MES].merge(carregar_custo(), on="mes", how="left")
    d["governo"] = pd.Categorical(d["governo"], MANDATOS)
    return d[d.base == 1].copy() if so_base else d


def feols(formula: str, dados: pd.DataFrame, vcov=None):
    """Regressão com efeitos fixos (pyfixest). Por padrão, erros-padrão agrupados por deputado e por mês."""
    import warnings

    import pyfixest as pf
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return pf.feols(formula, data=dados, vcov=vcov or DOIS_SENTIDOS)


def coef(m, termo: str):
    """(coeficiente, erro-padrão, valor-p, n) de um termo."""
    return float(m.coef()[termo]), float(m.se()[termo]), float(m.pvalue()[termo]), int(m._N)
