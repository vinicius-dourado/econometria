"""Roda a replicação inteira, na ordem do script R. Uso: python codigo/rodar_tudo.py

A Figura 1 depende de `govs_LA.rds`, que não está no repositório; se o arquivo
não for encontrado, o script avisa e segue para as demais figuras.
"""
import runpy
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

SCRIPTS = [
    "01_figura1_ideologia_al.py",
    "02_figura2_distancia_ideologica.py",
    "03_figura3_custos_de_governo.py",
]

for script in SCRIPTS:
    print(f"\n===== {script} =====", flush=True)
    try:
        runpy.run_path(str(AQUI / script), run_name="__main__")
    except SystemExit as erro:
        print(f"pulado: {erro}", flush=True)
