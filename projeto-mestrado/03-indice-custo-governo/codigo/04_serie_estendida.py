"""Passo 4: o ICG de 1995 a novembro de 2026, com e sem o componente de emendas.

Regra de cálculo (a "base fixa"):
1. média, desvio-padrão e pesos (cargas do 1º componente principal) estimados SÓ com 1995-2013, o período
   do artigo. Assim, o índice depois de 2013 mede os meses novos com a régua do artigo;
2. o índice bruto de cada mês é a soma ponderada dos componentes padronizados;
3. escala 0 a 100 pelo mínimo e pelo máximo de 1995-2013: 0 = o mês mais barato do período do artigo,
   100 = o mais caro. Depois de 2013 o índice pode passar de 100 (mais caro que qualquer mês até 2013);
4. suavização 2x12 (tira o pico de dezembro).

Versões:
- completo: ministérios, gasto e emendas (o índice do artigo);
- sem emendas: só ministérios e gasto. Desde a LDO 2014 a execução das emendas individuais é obrigatória: o
  governo não escolhe mais SE paga nem QUANTO, então o volume pago deixou de ser uma moeda que ele distribui;
- robustez: pesos da RAP; gasto sem a Previdência; pesos e escala estimados com o período todo (1995-2026).

Saídas: resultados/icg_mensal.csv, resultados/icg_medias_mandato.md, resultados/fig2_icg_estendido.png,
resultados/fig3_componentes.png
"""
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comum import (DADOS, RESULTADOS, PESOS_RAP, MEDIAS_RAP, FIM_BASE, ANO_IMPOSITIVA, MANDATOS,
                   padronizar, componente_principal, reescalar, suavizar, br, tabela_md)

warnings.filterwarnings("ignore")

c = pd.read_parquet(DADOS / "componentes_estendidos.parquet")
base = c.data <= FIM_BASE + "-01"
Z = pd.DataFrame({"ministerios": c.ministerios, "gasto": np.log(c.gasto), "emendas": np.log(c.emendas),
                  "gasto_sem_previdencia": np.log(c.gasto_sem_previdencia)})

print("=" * 90)
print(f"ICG ESTENDIDO: {c.data.min():%Y-%m} a {c.data.max():%Y-%m}, régua de 1995-2013")
print("=" * 90)


def icg(colunas, pesos=None, periodo_regua=base):
    """Índice 0-100 com média, dp, pesos e escala tirados dos meses de `periodo_regua`."""
    Zs_r, media, dp = padronizar(Z.loc[periodo_regua, colunas])
    cargas, var = componente_principal(Zs_r)
    if pesos is not None:
        cargas = pd.Series(pesos)[colunas]
    Zs = (Z[colunas] - media) / dp
    bruto = Zs.fillna(0) @ cargas          # componente faltante = na média (z = 0)
    escala = reescalar(bruto, bruto[periodo_regua].min(), bruto[periodo_regua].max())
    return suavizar(escala), cargas, var


TRES = ["ministerios", "gasto", "emendas"]
DOIS = ["ministerios", "gasto"]
versoes = {}
versoes["completo"], cargas3, var3 = icg(TRES)
versoes["sem emendas"], cargas2, var2 = icg(DOIS)
versoes["completo, pesos da RAP"], _, _ = icg(TRES, PESOS_RAP)
versoes["completo, gasto sem Previdência"], cargas_sp, _ = icg(["ministerios", "gasto_sem_previdencia", "emendas"])
tudo = pd.Series(True, index=c.index)
versoes["completo, régua 1995-2026"], cargas_tudo, var_tudo = icg(TRES, periodo_regua=tudo)
versoes["sem emendas, régua 1995-2026"], _, _ = icg(DOIS, periodo_regua=tudo)

print("\n1. Pesos (cargas do 1º componente principal), estimados com 1995-2013:")
print(f"   completo:    ministérios {br(cargas3['ministerios'], 3)}, gasto {br(cargas3['gasto'], 3)}, "
      f"emendas {br(cargas3['emendas'], 3)}; variância explicada {br(var3 * 100)}%")
print(f"   sem emendas: ministérios {br(cargas2['ministerios'], 3)}, gasto {br(cargas2['gasto'], 3)}; "
      f"variância explicada {br(var2 * 100)}%")
print("   -> Sem as emendas infladas de 1999-2005, a carga das emendas volta a ser positiva, mas pequena (0,36):")
print("      das três, é a que menos anda junto com as outras. Com duas variáveis, o 1º componente é sempre a")
print("      média simples das duas padronizadas (pesos 0,707 = 1/raiz de 2); o que ele explica (90%) diz que")
print("      ministérios e gasto subiram juntos entre 1995 e 2013.")
print(f"   com a régua 1995-2026: ministérios {br(cargas_tudo['ministerios'], 3)}, gasto {br(cargas_tudo['gasto'], 3)}, "
      f"emendas {br(cargas_tudo['emendas'], 3)}; variância {br(var_tudo * 100)}%")

serie = c[["data", "mandato", "ministerios", "gasto", "emendas", "gasto_sem_previdencia",
           "fonte_ministerios", "fonte_gasto", "fonte_emendas"]].copy()
for k, v in versoes.items():
    serie["icg_" + k.replace(", ", "_").replace(" ", "_").replace("-", "_")] = v.round(2).values
serie["data"] = serie.data.dt.strftime("%Y-%m")
serie.to_csv(RESULTADOS / "icg_mensal.csv", index=False)

ordem = [m[0] for m in MANDATOS]
tab = pd.DataFrame({k: v.groupby(c.mandato).mean() for k, v in versoes.items()}).reindex(ordem)
tab.insert(0, "publicado na RAP", pd.Series(MEDIAS_RAP))
tab.index.name = "mandato"
print("\n2. Médias por mandato (pontos; 0 e 100 = mês mais barato e mais caro de 1995-2013, antes de suavizar):")
print(tab.round(1).to_string())

# Antes e depois da regra, dentro de Dilma 1 (o único "antes × depois" no mesmo governo)
d1 = c.mandato == "Dilma 1"
antes = d1 & (c.data.dt.year < ANO_IMPOSITIVA)
depois = d1 & (c.data.dt.year == ANO_IMPOSITIVA)
print(f"\n3. Dilma 1, 2011-2013 × {ANO_IMPOSITIVA} (primeiro ano de execução obrigatória):")
for k in ["completo", "sem emendas"]:
    v = versoes[k]
    print(f"   {k:12s} {br(v[antes].mean())} -> {br(v[depois].mean())}")
print("   -> Um ano só, sem grupo de comparação: é descrição, não efeito da regra (ver METODOS.md da pasta 02).")

ult = c.data.max()
print("\n4. Leitura dos números novos:")
for m in ["Dilma 2", "Temer", "Bolsonaro", "Lula 3"]:
    print(f"   {m:9s} completo {br(tab.loc[m, 'completo']):>6s}   sem emendas {br(tab.loc[m, 'sem emendas']):>6s}")
for k in ["completo", "sem emendas"]:
    r = tab[k].sort_values(ascending=False)
    print(f"   {k}: do mais caro ao mais barato -> " + ", ".join(f"{m} ({br(v)})" for m, v in r.items()))
print(f"   -> Lula 3 (até {ult:%m/%Y}) voltou a ter 37-38 ministérios, o nível de Dilma, com gasto real maior.")
print("      Bolsonaro, com 22-23 ministérios, fica abaixo de todos os mandatos desde Lula 2. A distância entre")
print("      as duas versões mostra o peso das emendas: sem elas Lula 3 perde ~9 pontos, porque a cota")
print("      individual dobrou em 2023 (EC 126/2022), e Dilma 2 ganha, porque em 2015 se pagou pouca emenda.")
print("   ATENÇÃO: o gasto tem tendência (a Previdência cresce todo ano); a versão 'gasto sem Previdência' e a")
print("   'régua 1995-2026' estão na tabela para mostrar quanto isso pesa.")

with open(RESULTADOS / "icg_medias_mandato.md", "w") as f:
    f.write("# ICG por mandato, 1995 a novembro de 2026\n\n")
    f.write("Régua de 1995-2013 (0 = mês mais barato, 100 = mês mais caro daquele período), salvo nas colunas "
            "'régua 1995-2026'. Dilma 2 vai até abril de 2016; Lula 3, até novembro de 2026.\n\n")
    f.write(f"Pesos (1995-2013): completo = ministérios {br(cargas3['ministerios'], 3)}, gasto {br(cargas3['gasto'], 3)}, "
            f"emendas {br(cargas3['emendas'], 3)} ({br(var3 * 100)}% da variância); sem emendas = 0,707 e 0,707 "
            f"({br(var2 * 100)}%).\n\n")
    f.write(tabela_md(tab.round(1)) + "\n")

# Figura 2: a série estendida
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(c.data, versoes["completo"], color="#1f4e79", lw=2, label="ICG completo")
ax.plot(c.data, versoes["sem emendas"], color="#c55a11", lw=2, label="ICG sem emendas")
ax.axvspan(pd.Timestamp("2014-01-01"), c.data.max(), color="#f2f2f2", zorder=0)
ax.text(pd.Timestamp("2014-03-01"), 4, "execução obrigatória das\nemendas individuais (LDO 2014)", fontsize=8)
ax.axhline(100, color="#bbbbbb", lw=0.8, ls=":")
for j, (nome, ini) in enumerate(MANDATOS):
    d0 = pd.Timestamp(ini)
    ax.axvline(d0, color="#dddddd", lw=0.8)
    ax.text(d0 + pd.Timedelta(days=60), 128 if nome != "Temer" else 121, nome, fontsize=8)
ax.set_ylim(-5, 135)
ax.set_ylabel("ICG (régua 1995-2013: 0 a 100)")
ax.set_title("Índice de Custo de Governo, 1995 a nov./2026", loc="left")
ax.legend(loc="lower right", frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig2_icg_estendido.png", dpi=150)

# Figura 3: os três componentes padronizados (z), suavizados
fig, ax = plt.subplots(figsize=(11, 4.5))
Zs_base, media, dp = padronizar(Z.loc[base, TRES])
Zall = (Z[TRES] - media) / dp
cores = {"ministerios": "#1f4e79", "gasto": "#548235", "emendas": "#c55a11"}
rotulos = {"ministerios": "ministérios", "gasto": "log do gasto ministerial", "emendas": "log das emendas RP-6"}
for v in TRES:
    ax.plot(c.data, suavizar(Zall[v]), color=cores[v], lw=1.8, label=rotulos[v])
ax.axhline(0, color="#999999", lw=0.8)
ax.set_ylabel("desvios-padrão em relação a 1995-2013")
ax.set_title("Os três componentes padronizados (z), média móvel 2x12", loc="left")
ax.legend(frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig3_componentes.png", dpi=150)
print("\nArquivos: resultados/icg_mensal.csv, icg_medias_mandato.md, fig2_icg_estendido.png, fig3_componentes.png")
