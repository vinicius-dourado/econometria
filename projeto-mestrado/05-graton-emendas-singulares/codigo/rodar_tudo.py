"""Roda os passos em ordem e guarda a saída em resultados/saida_completa.txt.

Rodar da pasta 05-graton-emendas-singulares: python codigo/rodar_tudo.py [primeiro passo]
Os passos 1 e 2 baixam ~600 MB (3 GB abertos). Quem só quer refazer tabelas e figuras, com dados/ já montado,
pode começar do 4: python codigo/rodar_tudo.py 4"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ini = int(sys.argv[1]) if len(sys.argv) > 1 else 0
saida = []
for s in sorted(AQUI.glob("[0-9][0-9]_*.py")):
    if int(s.name[:2]) < ini:
        continue
    r = subprocess.run([sys.executable, "-W", "ignore", s.name], capture_output=True, text=True, cwd=AQUI)
    print(r.stdout)
    if r.returncode != 0:
        sys.exit(f"Falhou em {s.name}\n{r.stderr}")
    saida.append(f"\n##### {s.name}\n{r.stdout}")
(AQUI.parent / "resultados" / "saida_completa.txt").write_text("".join(saida))
