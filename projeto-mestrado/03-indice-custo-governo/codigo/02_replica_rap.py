"""Passo 2: refaz o ICG do artigo da RAP (Bertholini e Pereira, 2017) com os dados dos autores, 1995-2013.

Receita do artigo: três componentes mensais (número de ministérios, log do gasto ministerial, log das
emendas individuais executadas), análise de componentes principais com um fator, suavização por causa
de dezembro e escala de 0 a 100. Comparamos (a) as cargas e a variância explicada, (b) as médias por
mandato publicadas e (c) a série mês a mês publicada pelos autores em 2022.

Saídas: resultados/replica_medias_mandato.md, resultados/fig1_replica.png, dados/icg_replica.parquet
"""
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comum import (DADOS, RESULTADOS, PESOS_RAP, VARIANCIA_RAP, MEDIAS_RAP, MEDIAS_GO, INICIO_BASE, FIM_BASE,
                   padronizar, componente_principal, reescalar, suavizar, br, tabela_md)

warnings.filterwarnings("ignore")

c = pd.read_parquet(DADOS / "componentes_autores.parquet")
icg_aut = pd.read_parquet(DADOS / "icg_autores.parquet")
c = c[(c.data >= INICIO_BASE) & (c.data <= FIM_BASE + "-01")].reset_index(drop=True)
print("=" * 90)
print(f"RÉPLICA DO ICG DA RAP COM OS DADOS DOS AUTORES ({INICIO_BASE} a {FIM_BASE}, {len(c)} meses)")
print("=" * 90)

# 1. As três variáveis, como no artigo: ministérios em nível, gasto e emendas em logaritmo natural
Z = pd.DataFrame({"ministerios": c.ministerios, "gasto": np.log(c.gasto), "emendas": np.log(c.emendas)})
Zs, media, dp = padronizar(Z)
print("\n1. Componentes (média e desvio-padrão no período):")
for v in Z:
    print(f"   {v:12s} média {br(media[v], 2):>7s}  dp {br(dp[v], 2):>6s}")
print("   -> ministérios: número de pastas; gasto e emendas: log de reais de 2014. Padronizar (subtrair a")
print("      média e dividir pelo dp) põe as três na mesma régua: 1 = um desvio-padrão acima da média.")

# 2. Componente principal estimado com os dados dos autores
cargas, var = componente_principal(Zs)
print("\n2. Primeiro componente principal (matriz de correlação):")
print(f"   {'':12s} {'nossa carga':>12s} {'carga na RAP':>13s}")
for v in cargas.index:
    print(f"   {v:12s} {br(cargas[v], 3):>12s} {br(PESOS_RAP[v], 3):>13s}")
print(f"   variância explicada: {br(var * 100)}% (RAP: {br(VARIANCIA_RAP * 100)}%)")
print("   -> Os tamanhos batem (0,65/0,60/0,46 contra 0,62/0,61/0,50) e a variância explicada também,")
print("      mas a carga das EMENDAS sai NEGATIVA: com os dados da planilha, mês com mais emenda é mês de")
print("      índice MENOR. O motivo é o problema 2 do passo 1: em 1999-2005 as emendas estão infladas")
print("      (erro de unidade) justamente quando havia menos ministérios. A RAP publica as cargas todas")
print("      positivas; o mais provável é que tenha reportado o tamanho (valor absoluto) das cargas.")

# 3. O índice com os pesos publicados (positivos). Meses sem emendas (1995-1996) ficam na média (z = 0).
def indice(pesos):
    bruto = Zs.fillna(0) @ pd.Series(pesos)
    return suavizar(reescalar(bruto))   # escala 0-100 e depois suaviza (2x12)

versoes = {
    "pesos da RAP": indice(PESOS_RAP),
    "cargas estimadas (emenda negativa)": indice(cargas.to_dict()),
    "sem emendas": indice({"ministerios": PESOS_RAP["ministerios"], "gasto": PESOS_RAP["gasto"], "emendas": 0}),
}
c = c.merge(icg_aut, on="data", how="left")
tab = pd.DataFrame({k: c.assign(v=v).groupby("mandato", sort=False).v.mean() for k, v in versoes.items()})
tab.insert(0, "publicado na RAP", pd.Series(MEDIAS_RAP))
tab["série dos autores (2022)"] = c.groupby("mandato", sort=False).icg_autores.mean()
tab["publicado em 2022"] = pd.Series(MEDIAS_GO)
tab.index.name = "mandato"
print("\n3. Médias por mandato (pontos do ICG, 0 a 100):")
print(tab.round(1).to_string())
dif = (tab["pesos da RAP"] - tab["publicado na RAP"])
print(f"\n   -> Com os pesos da RAP, FHC 1, Lula 2 e Dilma 1 ficam a menos de 1,5 ponto do publicado; Lula 1 fica")
print(f"      {br(abs(dif['Lula 1']))} pontos abaixo e FHC 2 {br(dif['FHC 2'])} pontos acima. FHC 2 (1999-2002) é")
print("      exatamente onde as emendas estão infladas 1.000 vezes: o índice sobe por causa do erro de unidade.")
print("      A ordem dos mandatos (FHC 1 < FHC 2 < Lula 1 < Lula 2 < Dilma 1) é a mesma do artigo.")
corr = {k: np.corrcoef(v[c.icg_autores.notna()], c.icg_autores.dropna())[0, 1] for k, v in versoes.items()}
print("\n4. Correlação mês a mês com a série que os autores publicaram em 2022 (ICG_scores.rds):")
for k, r in corr.items():
    print(f"   {k:38s} {br(r, 2)}")
print("   -> A série de 2022 é outra safra (escala refeita com 1995-2016 e outros ajustes), por isso as médias")
print("      dela (36, 59, 90...) não são as da RAP (14, 37, 63...). Mesmo assim a correlação passa de 0,8.")

with open(RESULTADOS / "replica_medias_mandato.md", "w") as f:
    f.write("# Réplica do ICG (RAP 2017) com os dados dos autores, 1995-2013\n\n")
    f.write(f"Cargas estimadas: ministérios {br(cargas['ministerios'], 3)}, gasto {br(cargas['gasto'], 3)}, "
            f"emendas {br(cargas['emendas'], 3)}; variância explicada {br(var * 100)}% "
            f"(RAP: 0,619; 0,608; 0,497; 70,8%).\n\n")
    f.write("Médias por mandato, em pontos do ICG (0 a 100):\n\n")
    f.write(tabela_md(tab.round(1)) + "\n")

pd.DataFrame({"data": c.data, **{k: v.values for k, v in versoes.items()}}).to_parquet(DADOS / "icg_replica.parquet")

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(c.data, versoes["pesos da RAP"], color="#1f4e79", lw=2, label="Réplica (pesos da RAP, dados dos autores)")
ax.plot(c.data, c.icg_autores, color="#999999", lw=1.5, ls="--", label="Série publicada pelos autores em 2022")
for nome, ini in [("FHC 1", "1995"), ("FHC 2", "1999"), ("Lula 1", "2003"), ("Lula 2", "2007"), ("Dilma 1", "2011")]:
    d0 = pd.Timestamp(ini)
    ax.axvline(d0, color="#dddddd", lw=0.8)
    ax.text(d0 + pd.Timedelta(days=120), 102, f"{nome}\nRAP: {br(MEDIAS_RAP[nome])}", fontsize=8, va="bottom")
ax.set_ylim(0, 118)
ax.set_ylabel("ICG (0 a 100)")
ax.set_title("Índice de Custo de Governo, 1995-2013: réplica × série dos autores", loc="left")
ax.legend(loc="lower right", fontsize=8, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig1_replica.png", dpi=150)
print("\nFigura: resultados/fig1_replica.png")
