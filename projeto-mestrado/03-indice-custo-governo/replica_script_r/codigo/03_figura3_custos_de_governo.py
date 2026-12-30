"""Figura 3: custos de governo repartidos entre presidente e coalizão, 1995-2016.

Traduz o bloco `## Fig 3 ----` do script R: área empilhada de `ICG_coal` e
`ICG_pres` (que somam `ICG100`), com faixas de fundo e o nome de cada mandato
escrito na vertical no mês em que ele começa.

Diferença em relação ao R: lá o `geom_rect(fill = term)` e o
`geom_area(fill = var)` dividem a mesma escala de preenchimento, então os tons
das faixas saem da lista reciclada `rep(c("grey30", "grey70"), 5)`. Aqui as
faixas são uma alternância de cinza bem claro, que é a leitura visual
pretendida (`alpha = 0.10`), e as duas séries empilhadas ficam com as cores da
paleta categórica.
"""
from __future__ import annotations

from comum import (
    AZUL,
    GRADE,
    LARANJA,
    RESULTADOS,
    SUPERFICIE,
    TEXTO2,
    anos,
    carregar_icg,
    carregar_mandatos,
    configurar_matplotlib,
    para_timestamp,
    tema,
)

configurar_matplotlib()
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

icg = carregar_icg()
mandatos = carregar_mandatos(icg)

x = para_timestamp(icg["date_yearmon"])
inicio = para_timestamp(mandatos["start"])
# `end` é o último mês do mandato; a faixa vai até o começo do mês seguinte
fim = para_timestamp(mandatos["end"] + 1)

fig, ax = plt.subplots(figsize=(8, 5), dpi=200)

# Faixas de fundo por mandato, alternando para separar um do outro
for i, (a, b) in enumerate(zip(inicio, fim)):
    if i % 2 == 0:
        ax.axvspan(a, b, color="#000000", alpha=0.045, lw=0, zorder=1)

ax.stackplot(
    x,
    icg["ICG_coal"],
    icg["ICG_pres"],
    colors=[AZUL, LARANJA],
    labels=["ICG Coalizão", "ICG Presidente"],
    edgecolor=SUPERFICIE,
    linewidth=2,  # folga de 2px entre os dois preenchimentos
    zorder=2,
)

# Nome do mandato na vertical, a partir do topo
for mandato, a in zip(mandatos["term"], inicio):
    ax.annotate(
        mandato,
        xy=(a, 100),
        xytext=(3, -2),
        textcoords="offset points",
        rotation=90,
        ha="left",
        va="top",
        fontsize=8,
        color=TEXTO2,
        zorder=4,
        # Contorno claro para o nome continuar legível sobre as áreas cheias
        path_effects=[pe.withStroke(linewidth=2.5, foreground=SUPERFICIE)],
    )

ax.set_ylabel("Custos de governo")
ax.set_xlabel("")
ax.set_xlim(x.min(), x.max())
ax.set_ylim(0, 105)
anos(ax, passo=3)
tema(ax, grade="y")
ax.grid(axis="y", color=GRADE, lw=0.8, zorder=3)

ax.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.0),
    ncol=2,
    frameon=False,
    fontsize=9,
    labelcolor=TEXTO2,
    handlelength=1.2,
    handleheight=1.0,
)

fig.tight_layout()
RESULTADOS.mkdir(exist_ok=True)
saida = RESULTADOS / "figura3_custos_de_governo.png"
fig.savefig(saida)
print("Figura salva em", saida)

# Tabela de apoio: os mandatos usados nas faixas e seus valores médios
tabela = mandatos[["term", "start", "end", "ICG100", "ICG_coal", "ICG_pres", "coal_PIE"]]
destino = RESULTADOS / "mandatos_medias.csv"
tabela.to_csv(destino, index=False)
print("Tabela salva em", destino)
print(tabela.to_string(index=False))
