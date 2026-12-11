"""Funções usadas por todas as lições dos capítulos 2 e 3.

As bases vêm do pacote `wooldridge` (pip install wooldridge), que traz os dados
usados no livro *Introdução à Econometria*, de Jeffrey Wooldridge.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # salva figuras em arquivo, sem abrir janelas
import wooldridge

PASTA = Path(__file__).resolve().parent.parent
RESULTADOS = PASTA / "resultados"
RESULTADOS.mkdir(exist_ok=True)


def carregar(nome: str):
    """Devolve a base `nome` do livro como um DataFrame do pandas."""
    return wooldridge.data(nome)


def br(x: float, casas: int = 3) -> str:
    """Escreve um número com vírgula decimal, como se escreve no Brasil."""
    texto = f"{x:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x: float, casas: int = 1) -> str:
    """Escreve uma proporção (0,083) como porcentagem (8,3%)."""
    return br(100 * x, casas) + "%"


def titulo(t: str) -> None:
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def leia(texto: str) -> None:
    """Imprime a interpretação de um resultado, logo abaixo dele."""
    print("  -> " + texto)
