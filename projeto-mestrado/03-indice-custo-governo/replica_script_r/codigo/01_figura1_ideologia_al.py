"""Figura 1: diferenças ideológicas entre Executivo e Legislativo na América Latina.

Traduz o bloco `## Fig 1 ----` do script R. Um ponto por governo (sigla do país
mais os dois últimos dígitos do ano), ordenado pela diferença ideológica e
separado em painéis pela categoria de controle das casas legislativas. O Brasil
aparece destacado dos demais casos.

Depende de `govs_LA.rds`, que não acompanha este repositório.
"""
from __future__ import annotations

import pandas as pd

from comum import (
    AZUL,
    GOVS_LA_RDS,
    GRADE,
    LARANJA,
    RESULTADOS,
    TEXTO,
    TEXTO2,
    _ler_rds,
    configurar_matplotlib,
    tema,
)

configurar_matplotlib()
import matplotlib.pyplot as plt  # noqa: E402

govs = _ler_rds(GOVS_LA_RDS)
# Os nomes vêm do R com ponto; mantemos como estão e só garantimos os tipos.
govs["div.gov"] = pd.to_numeric(govs["div.gov"], errors="coerce")
# `paste0(ifs, str_sub(year, -2))`: "arg" + "13". O ano vem como float do .rds,
# então precisa virar inteiro antes de cortar os dois últimos dígitos.
govs["rotulo"] = (
    govs["ifs"].astype(str) + govs["year"].astype(int).astype(str).str[-2:]
)
govs["brasil"] = govs["ifs"].astype(str) == "bra"

# `facet_wrap()` sobre texto ordena os painéis alfabeticamente
paineis = sorted(c for c in govs["allhouse.cat"].astype(str).unique() if c != "nan")
fig, axes = plt.subplots(
    1, len(paineis), figsize=(6, 7), dpi=200, sharex=True, gridspec_kw={"wspace": 0.45}
)
axes = [axes] if len(paineis) == 1 else list(axes)

for ax, painel in zip(axes, paineis):
    g = govs[govs["allhouse.cat"].astype(str) == painel].sort_values("div.gov")
    # `reorder(..., div.gov)`: o eixo y é ordenado pela própria diferença
    ax.scatter(
        g["div.gov"],
        g["rotulo"],
        s=28,
        c=[LARANJA if b else AZUL for b in g["brasil"]],
        zorder=3,
        linewidths=0,
    )
    ax.axvline(0, ls=(0, (4, 3)), color="#999999", lw=1, zorder=1)
    ax.set_title(painel, color=TEXTO, fontsize=9, loc="left")
    ax.grid(axis="y", color=GRADE, lw=0.7)
    ax.grid(axis="x", color=GRADE, lw=0.3)
    ax.set_axisbelow(True)
    tema(ax, grade="")
    ax.tick_params(labelsize=6)
    ax.margins(y=0.02)

for ax in axes:
    ax.set_xlabel("Diferenças ideológicas", fontsize=8, color=TEXTO2)

# Identidade também por rótulo, não só por cor
axes[0].scatter([], [], s=28, c=LARANJA, label="Brasil", linewidths=0)
axes[0].scatter([], [], s=28, c=AZUL, label="Demais países", linewidths=0)
fig.legend(
    *axes[0].get_legend_handles_labels(),
    loc="lower center",
    ncol=2,
    frameon=False,
    fontsize=8,
    labelcolor=TEXTO2,
)

fig.tight_layout(rect=(0, 0.04, 1, 1))
RESULTADOS.mkdir(exist_ok=True)
saida = RESULTADOS / "figura1_ideologia_america_latina.png"
fig.savefig(saida)
print("Figura salva em", saida)
