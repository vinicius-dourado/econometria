"""Roda os passos 1 a 5 em ordem e guarda a saída em resultados/saida_completa.txt.

Os passos 0 (coleta do Portal e agregação das emendas do gold) são opcionais: os insumos já estão no
repositório. Rodar: python codigo/rodar_tudo.py (a partir da pasta 03-indice-custo-governo)."""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
saida = []
for s in ["01_dados_autores.py", "02_replica_rap.py", "03_componentes_publicos.py", "04_serie_estendida.py", "05_replica_corrigida.py"]:
    r = subprocess.run([sys.executable, str(AQUI / s)], capture_output=True, text=True, cwd=AQUI.parent)
    print(r.stdout)
    if r.returncode != 0:
        print(r.stderr)
        sys.exit(f"Falhou em {s}")
    saida.append(f"\n##### {s}\n{r.stdout}")
(AQUI.parent / "resultados" / "saida_completa.txt").write_text("".join(saida))
