"""Roda todas as lições e o gabarito, em ordem. Uso: python codigo/rodar_tudo.py"""
import runpy
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for script in ["01_teste_t.py", "02_intervalo_confianca.py",
               "03_teste_f.py", "04_exercicios_gabarito.py"]:
    print(f"\n\n######## {script} ########")
    runpy.run_path(str(AQUI / script), run_name="__main__")
