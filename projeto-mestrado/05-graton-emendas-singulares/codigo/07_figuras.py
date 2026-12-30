"""Passo 7: as duas figuras do guia."""
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from comum import RESULTADOS

AZUL, LARANJA, TINTA, MUDO, FUNDO = "#257de0", "#f47230", "#191919", "#9c9c9c", "#ffffff"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c3c2b7",
                     "text.color": TINTA, "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
                     "figure.facecolor": FUNDO, "axes.facecolor": FUNDO, "axes.grid": True, "axes.grid.axis": "y",
                     "grid.color": "#e1e0d9", "grid.linewidth": .7, "axes.axisbelow": True, "legend.frameon": False})
S = pd.read_csv(RESULTADOS / "serie_anual.csv", index_col="ano")
S = S.reindex(range(2002, 2021))


def corte(ax, y):
    ax.axvline(2013.5, color=MUDO, lw=1, ls=(0, (3, 3)))
    ax.text(2013.6, y, "execução obrigatória\n(desde 2014)", color="#666666", fontsize=8.5, va="top")


fig, ax = plt.subplots(figsize=(8.5, 4.4))
for c, cor, n in (("tx_emp", AZUL, "Empenhado"), ("tx_pago1", LARANJA, "Pago até o ano seguinte")):
    ax.plot(S.index, 100 * S[c], color=cor, lw=2, marker="o", ms=6, mec=FUNDO, mew=1.2, label=n)
ax.set_ylim(0, 100)
ax.set_xticks(range(2002, 2021, 2))
ax.set_ylabel("% do valor aprovado, média dos deputados")
ax.set_title("Quanto das emendas singulares foi executado", loc="left", fontweight="bold")
corte(ax, 99)
ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, .99))
fig.text(.01, .01, "Sem 2003 (não há base de dezembro). O pago até o ano seguinte vai até 2019. Só linhas de um único autor.", fontsize=8, color="#666666")
fig.tight_layout(rect=(0, .04, 1, 1))
fig.savefig(RESULTADOS / "fig1_execucao.png", dpi=170)

fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.4), sharex=True)
for ax, x, t in ((axs[0], "b_apoio_t1_tx_emp", "Sempre com o governo menos nunca"),
                 (axs[1], "b_coligacao_tx_emp", "Partido da coligação menos os demais")):
    y = 100 * S[x]
    ax.bar(S.index, y, color=[AZUL if a < 2014 else LARANJA for a in S.index], width=.72)
    ax.axhline(0, color="#c3c2b7", lw=1)
    ax.set_title(t, loc="left", fontsize=10.5, fontweight="bold")
    ax.set_xticks(range(2002, 2021, 3))
    ax.set_ylim(-6, 75 if x.startswith("b_apoio") else 25)
    corte(ax, 74 if x.startswith("b_apoio") else 24.6)
axs[0].set_ylabel("diferença no empenhado (pontos percentuais)")
axs[1].text(2018.6, 1, "sem\ncoligação", fontsize=8, color="#666666")
fig.suptitle("O prêmio político no empenho das emendas, ano a ano", x=.01, ha="left", fontweight="bold")
fig.tight_layout()
fig.savefig(RESULTADOS / "fig2_premio.png", dpi=170)
