"""Roda todas as lições e o gabarito, em ordem. Uso: python codigo/rodar_tudo.py"""
import runpy
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for script in ["01_regressao_simples.py", "02_regressao_multipla.py",
               "03_vies_variavel_omitida.py", "04_exercicios_gabarito.py"]:
    print(f"\n\n######## {script} ########")
    runpy.run_path(str(AQUI / script), run_name="__main__")
