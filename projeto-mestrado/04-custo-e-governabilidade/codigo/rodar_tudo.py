"""Roda os passos 0 a 5 em ordem e guarda a saída em resultados/saida_completa.txt.

Rodar a partir da pasta 04-custo-e-governabilidade: python codigo/rodar_tudo.py
Precisa do chamberofdeputiesBrazil clonado ao lado deste repositório (ou CHAMBER_DIR). O passo 5 lê o gold
do emendas-parlamentares (GCS_SA_KEY_JSON), com cache em dados/."""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
saida = []
for s in ["00_montar_painel.py", "01_series_no_tempo.py", "02_painel_efeitos_fixos.py", "03_componentes.py",
          "04_direcao_e_comparacoes.py", "05_empenho_pagamento_andamento.py"]:
    r = subprocess.run([sys.executable, "-W", "ignore", str(AQUI / s)], capture_output=True, text=True,
                       cwd=AQUI.parent)
    print(r.stdout)
    if r.returncode != 0:
        print(r.stderr)
        sys.exit(f"Falhou em {s}")
    saida.append(f"\n##### {s}\n{r.stdout}")
(AQUI.parent / "resultados" / "saida_completa.txt").write_text("".join(saida))
