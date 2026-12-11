"""Figura 1 do artigo: relação suavizada (lowess) entre a nota do professor e a prova cega.

Corresponde a `replicate_figure1.do`: amostra de turmas cujo professor respondeu ao
questionário, prova de Matemática restandardizada nessa subamostra, lowess com a
largura de banda padrão do Stata (0,8) e sem iterações robustas.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.nonparametric.smoothers_lowess import lowess

from comum import RESULTADOS, carregar

AZUL, LARANJA = "#257de0", "#f47230"  # slots 1 e 2 da paleta categórica
TEXTO, TEXTO2 = "#191919", "#666666"

df = carregar().query("trespondingQ == 1").copy()
df["z"] = (df.zscore_mat2010 - df.zscore_mat2010.mean()) / df.zscore_mat2010.std()

fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
for nome, col, cor, estilo in (("Brancos", "rstd_white", AZUL, "-"), ("Negros", "rstd_black", LARANJA, "--")):
    g = df[(df[col] == 1) & (df.z > -3) & (df.z < 3)]
    curva = lowess(g.zmathg_2010, g.z, frac=0.8, it=0, delta=0.01 * (g.z.max() - g.z.min()))
    ax.plot(curva[:, 0], curva[:, 1], color=cor, lw=2, ls=estilo)
    ax.annotate(nome, xy=(curva[-1, 0], curva[-1, 1]), xytext=(6, 0), textcoords="offset points",
                va="center", color=TEXTO, fontsize=10)

ax.set_xlabel("Prova cega de Matemática 2010 (z-score)", color=TEXTO2)
ax.set_ylabel("Nota de Matemática dada pelo professor 2010 (z-score)", color=TEXTO2)
ax.set_title("Para a mesma nota na prova cega, alunos negros recebem notas menores", loc="left", color=TEXTO, fontsize=11)
ax.grid(axis="y", color="#e5e5e5", lw=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#bbbbbb")
ax.tick_params(colors=TEXTO2)
ax.set_xlim(-3, 3.6)
fig.tight_layout()
RESULTADOS.mkdir(exist_ok=True)
fig.savefig(RESULTADOS / "figura1_lowess.png")
print("Figura salva em", RESULTADOS / "figura1_lowess.png")
