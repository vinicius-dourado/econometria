"""Roda todos os experimentos do cap. 4 em ordem e grava a saída em resultados/saida_completa.txt.

Antes, roda o 00_montar_painel.py da pasta 01 (monta ou atualiza o painel e os pagamentos a partir do gold)."""
import contextlib
import io
import runpy
import subprocess
import sys
import warnings
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PASTA_01 = PASTA.parent.parent / "01-experimentos-caps-02-03" / "codigo"
SCRIPTS = ["01_distribuicao_amostral.py", "02_teste_t.py", "03_intervalos.py", "04_combinacao_linear.py",
           "05_teste_F.py", "06_erros_padrao_realistas.py", "07_relatar.py", "08_viabilidade_desenho.py",
           "09_portas_dos_desenhos.py"]

subprocess.run([sys.executable, "00_montar_painel.py"], cwd=PASTA_01, check=True, stdout=subprocess.DEVNULL)
sys.path.insert(0, str(PASTA))
buf = io.StringIO()
warnings.filterwarnings("ignore", category=UserWarning)   # avisos de formato do pandas/statsmodels
warnings.filterwarnings("ignore", category=FutureWarning)
for s in SCRIPTS:
    with contextlib.redirect_stdout(buf):
        print(f"\n\n######## {s} ########")
        runpy.run_path(str(PASTA / s), run_name="__main__")
(PASTA.parent / "resultados" / "saida_completa.txt").write_text(buf.getvalue(), encoding="utf-8")
print(buf.getvalue())
