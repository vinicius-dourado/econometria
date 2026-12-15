"""Roda todos os experimentos em ordem e grava a saída em resultados/saida_completa.txt."""
import contextlib
import io
import runpy
import warnings
from pathlib import Path

PASTA = Path(__file__).resolve().parent
SCRIPTS = ["00_montar_painel.py", "01_apoio_antes_depois.py", "02_emendas_e_apoio.py",
           "03_quem_recebe.py", "04_outras_moedas.py", "05_quando_paga.py", "06_pagamento_e_voto.py"]

buf = io.StringIO()
warnings.filterwarnings("ignore", category=UserWarning)   # avisos de formato do pandas/statsmodels
for s in SCRIPTS:
    with contextlib.redirect_stdout(buf):
        print(f"\n\n######## {s} ########")
        runpy.run_path(str(PASTA / s), run_name="__main__")
(PASTA.parent / "resultados" / "saida_completa.txt").write_text(buf.getvalue(), encoding="utf-8")
print(buf.getvalue())
