"""Figura 2: distância ideológica entre a coalizão e o Congresso, 1988-2017.

Traduz o bloco `## Fig 2 ----` do script R: uma linha por mandato, alternando
duas tonalidades para separar mandatos vizinhos, com o nome do mandato escrito
no mês inicial, na altura do valor mais extremo do período e do lado de fora do
zero (o `vjust = -sign(y)` do original).

Diferença em relação ao R: lá o `scale_colour_manual` recebe os mandatos já
convertidos em texto, então a alternância de tons segue a ordem alfabética e
dois pares vizinhos acabam com a mesma cor (Sarney/Collor e Rousseff 2/Temer).
Aqui a alternância é cronológica, que é o efeito pretendido. A identidade de
cada linha vem do rótulo escrito ao lado dela, não da cor.
"""
from __future__ import annotations

from comum import (
    CINZA_CLARO,
    CINZA_ESCURO,
    MANDATOS,
    RESULTADOS,
    TEXTO,
    anos,
    carregar_coalmngm,
    configurar_matplotlib,
    para_timestamp,
    tema,
)

configurar_matplotlib()
import matplotlib.pyplot as plt  # noqa: E402

df = carregar_coalmngm().copy()
df["term"] = df["term"].astype(str).str.replace("Temer 1", "Temer", regex=False)
df["x"] = para_timestamp(df["date_yearmon"])
ordem = [m.replace("Temer 1", "Temer") for m in MANDATOS]

LIMITE = 3  # `scale_y_continuous(limits = c(-3, 3))`

fig, ax = plt.subplots(figsize=(8, 6), dpi=200)
ax.axhline(0, color="#999999", lw=1, zorder=2)

for i, mandato in enumerate(ordem):
    g = df[df["term"] == mandato].sort_values("x")
    if g.empty:
        continue
    cor = (CINZA_CLARO, CINZA_ESCURO)[i % 2]
    ax.plot(g["x"], g["ideo_dist_coal_con"], color=cor, lw=2, zorder=3)

    # Rótulo no mês inicial, na altura do valor de maior módulo do mandato,
    # do lado de fora do zero (o `vjust = -sign(y)` do original). Perto da
    # borda do eixo o rótulo é jogado para dentro, senão ficaria cortado.
    extremo = g.loc[g["ideo_dist_coal_con"].abs().idxmax(), "ideo_dist_coal_con"]
    acima = extremo > 0
    if abs(extremo) > LIMITE - 0.3:
        acima = not acima
    ax.annotate(
        mandato,
        xy=(g["x"].iloc[0], extremo),
        xytext=(2, 7 if acima else -7),
        textcoords="offset points",
        ha="left",
        va="bottom" if acima else "top",
        fontsize=10,
        fontweight="bold",
        color=TEXTO,
        zorder=4,
    )

ax.set_ylim(-LIMITE, LIMITE)
ax.set_ylabel("Diferença ideológica")
ax.set_xlabel("")
anos(ax, passo=2)
tema(ax, grade="y")
ax.grid(axis="x", color="#f0f0f0", lw=0.4)

fig.tight_layout()
RESULTADOS.mkdir(exist_ok=True)
saida = RESULTADOS / "figura2_distancia_coalizao_congresso.png"
fig.savefig(saida)
print("Figura salva em", saida)
