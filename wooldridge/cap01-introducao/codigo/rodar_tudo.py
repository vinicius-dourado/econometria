"""Roda todas as lições e o gabarito, em ordem. Uso: python codigo/rodar_tudo.py"""
import runpy
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for script in ["01_tipos_de_dados.py", "02_causalidade_ceteris_paribus.py", "03_exercicios_gabarito.py"]:
    print(f"\n\n######## {script} ########")
    runpy.run_path(str(AQUI / script), run_name="__main__")
