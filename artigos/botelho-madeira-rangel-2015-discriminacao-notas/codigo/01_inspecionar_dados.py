"""Inspeciona a base do pacote de replicação (openICPSR 113617).

Uso: python codigo/01_inspecionar_dados.py [caminho/para/arquivo.dta]
"""
import sys
from pathlib import Path

import pyreadstat

PASTA = Path(__file__).resolve().parents[1]
ARQUIVO = PASTA / "dados" / "racial_discrimination_grading_AEJ.dta"


def main(caminho: Path) -> None:
    if not caminho.exists():
        sys.exit(f"Base não encontrada em {caminho}. Baixe o pacote no openICPSR e coloque o .dta em dados/.")
    df, meta = pyreadstat.read_dta(caminho)
    print(f"Observações: {len(df):,}  Variáveis: {df.shape[1]}\n")
    for col in df.columns:
        rotulo = meta.column_names_to_labels.get(col) or ""
        print(f"{col:<32} {str(df[col].dtype):<10} faltantes={df[col].isna().mean():6.1%}  {rotulo}")
    if meta.variable_value_labels:
        print("\nRótulos de valores:")
        for col, rotulos in meta.variable_value_labels.items():
            print(f"  {col}: {rotulos}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ARQUIVO)
