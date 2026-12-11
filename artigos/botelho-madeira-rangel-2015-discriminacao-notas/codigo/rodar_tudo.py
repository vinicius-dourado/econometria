"""Roda toda a replicação, na ordem do do-file mestre. Uso: python codigo/rodar_tudo.py"""
import runpy
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for script in ["02_figura1.py", "03_tabela1_mqo.py", "04_tabela2_iv.py", "05_tabela3_subamostras.py",
               "06_tabela4_aprendizado.py", "07_tabelaA1_descritivas.py"]:
    print(f"\n===== {script} =====", flush=True)
    runpy.run_path(str(AQUI / script), run_name="__main__")
