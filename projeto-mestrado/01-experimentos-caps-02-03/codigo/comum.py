"""Funções usadas por todos os experimentos desta pasta.

Os dados vêm do repositório `chamberofdeputiesBrazil` (votações da Câmara, gabinetes e, em
`dados/emendas/bronze`, os empenhos de emendas do Portal da Transparência). Clone-o ao lado deste
repositório ou aponte a variável de ambiente CHAMBER_DIR para ele.
"""
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # salva figuras em arquivo, sem abrir janelas
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

PASTA = Path(__file__).resolve().parent.parent
RESULTADOS = PASTA / "resultados"
DADOS = PASTA / "dados"
RESULTADOS.mkdir(exist_ok=True)
DADOS.mkdir(exist_ok=True)

CHAMBER = Path(os.environ.get("CHAMBER_DIR", PASTA.parents[2] / "chamberofdeputiesBrazil")).resolve()
PAINEL = DADOS / "painel_deputado_ano.parquet"

# Datas e limites usados nas análises (constantes nomeadas, nunca números soltos no meio do código)
ANO_EC86 = 2015            # EC 86/2015: emendas individuais impositivas (promulgada em 17/03/2015)
ANO_EC100 = 2020           # EC 100/2019: bancada impositiva a partir do orçamento de 2020
ANOS_RP9 = (2020, 2022)    # emendas de relator (RP-9), até o julgamento do STF em dez./2022
MIN_VOTOS_ANO = 20         # mínimo de votações no ano para calcular a taxa de apoio do deputado
ORIENTACAO_PRINCIPAL = ("1_oficial", "2_bancada_governo")   # convenção do chamberofdeputiesBrazil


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


def mqo(formula: str, dados: pd.DataFrame):
    """Estima por MQO (mínimos quadrados ordinários) e devolve o modelo do statsmodels."""
    return smf.ols(formula, data=dados).fit()


def br(x: float, casas: int = 3) -> str:
    """Escreve um número com vírgula decimal, como se escreve no Brasil."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/d"
    texto = f"{x:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x: float, casas: int = 1) -> str:
    """Escreve uma proporção (0,083) como porcentagem (8,3%)."""
    return br(100 * x, casas) + "%"


def pp(x: float, casas: int = 1) -> str:
    """Escreve uma diferença de proporções (0,083) em pontos percentuais (8,3 p.p.)."""
    return br(100 * x, casas) + " p.p."


def titulo(t: str) -> None:
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def leia(texto: str) -> None:
    """Imprime a interpretação de um resultado, logo abaixo dele."""
    print("  -> " + texto.replace("p.p..", "p.p."))


def tabela_coef(modelos: dict, termos: list) -> str:
    """Tabela em texto com os coeficientes de vários modelos lado a lado (sem erros-padrão:
    inferência é assunto do cap. 4)."""
    nomes = list(modelos)
    linhas = [f"{'':28s}" + "".join(f"{n:>16s}" for n in nomes)]
    for t in termos:
        cel = []
        for m in modelos.values():
            cel.append(br(m.params[t], 4) if t in m.params else "")
        linhas.append(f"{t:28s}" + "".join(f"{c:>16s}" for c in cel))
    linhas.append(f"{'R²':28s}" + "".join(f"{br(m.rsquared, 3):>16s}" for m in modelos.values()))
    linhas.append(f"{'n':28s}" + "".join(f"{int(m.nobs):>16d}" for m in modelos.values()))
    return "\n".join(linhas)
