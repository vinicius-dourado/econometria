"""Passo 4: a reconstrução do ICG de janeiro de 2007 (Lula 2) a novembro de 2026.

Por que começar em 2007? As emendas da planilha dos autores têm erro de unidade entre 1999 e 2005. De 1999 a
2001 dá para consertar (os valores estão exatamente 1.000 vezes maiores), mas de 2002 a 2005 não: os totais
ficam entre R$ 19 e 50 bilhões por ano, sem um fator único que os corrija. Como 1995-96 também não tem
emendas, decidimos (Vinicius, 15/12/2026) reconstruir só de Lula 2 em diante. A réplica de 1995-2013
(passo 2) fica como registro.

Regra de cálculo:
1. cada componente é padronizado (escore z) com média e desvio-padrão de 2007-2026;
2. os pesos são os do artigo da RAP (ministérios 0,619, gasto 0,608, emendas 0,497), aplicados ao componente
   equivalente de cada versão. As cargas de um componente principal estimado só com 2007-2026 saem com o
   sinal dos ministérios NEGATIVO (eles caem com Bolsonaro enquanto gasto e emendas sobem), o que mediria
   o contrário de "custo". Elas são impressas como diagnóstico, não usadas;
3. índice bruto do mês = soma ponderada dos z. Se um componente falta no mês, os pesos dos que existem são
   reescalados para somar o mesmo que a soma de todos os pesos (reponderação);
4. escala 0 a 100 pelo mínimo e pelo máximo do bruto em 2007-2026; depois, média móvel 2x12.

Versões:
- original: ministérios, log do gasto real, log das emendas pagas (as variáveis do artigo);
- ajustado: troca o gasto por "gasto sem Previdência, em % do PIB" (tira a tendência da Previdência, o buraco
  de out/2015-2016 e o crescimento da economia);
- ajustado sem emendas: só ministérios e gasto ajustado. Desde a LDO 2014 o governo não escolhe SE paga a
  emenda individual nem QUANTO, então o volume pago deixou de ser uma moeda que ele distribui;
- coalizão: ministérios entregues a partidos aliados (sem o partido do presidente e sem os sem partido,
  gabinetes do Ipea), gasto ajustado e emendas discricionárias (até 2013 todas; 2017-19 RP-7; 2020+ RP-8 +
  RP-9; 2014-2016 faltante).

Saídas: resultados/icg_mensal.csv, resultados/icg_medias_mandato.md, resultados/fig2_icg_estendido.png,
resultados/fig3_componentes.png
"""
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comum import (DADOS, RESULTADOS, ANO_IMPOSITIVA, MANDATOS, PESOS_RAP, padronizar, componente_principal, reescalar,
                   suavizar, br, tabela_md)

warnings.filterwarnings("ignore")

INICIO = "2007-01-01"
c = pd.read_parquet(DADOS / "componentes_estendidos.parquet")
c = c[c.data >= INICIO].reset_index(drop=True)

X = pd.DataFrame({
    "ministerios": c.ministerios.astype(float),
    "ministerios_aliados": c.ministerios_aliados.astype(float),
    "log_gasto": np.log(c.gasto.astype(float)),
    "log_gasto_sp_pib": np.log(c.gasto_sem_previdencia_pct_pib.astype(float)),
    "log_emendas": np.log(c.emendas.astype(float)),
    "log_emendas_disc": np.log(c.emendas_discricionarias.astype(float)),
})
ROTULOS = {"ministerios": "ministérios", "ministerios_aliados": "ministérios de aliados",
           "log_gasto": "log gasto real", "log_gasto_sp_pib": "log gasto sem Previdência (% PIB)",
           "log_emendas": "log emendas pagas", "log_emendas_disc": "log emendas discricionárias"}

VERSOES = {
    "original": ["ministerios", "log_gasto", "log_emendas"],
    "ajustado": ["ministerios", "log_gasto_sp_pib", "log_emendas"],
    "ajustado sem emendas": ["ministerios", "log_gasto_sp_pib"],
    "coalizão": ["ministerios_aliados", "log_gasto_sp_pib", "log_emendas_disc"],
}
COLUNA = {"original": "icg_original", "ajustado": "icg_ajustado",
          "ajustado sem emendas": "icg_ajustado_sem_emendas", "coalizão": "icg_coalizao"}


EQUIVALENTE = {"ministerios": "ministerios", "ministerios_aliados": "ministerios", "log_gasto": "gasto",
               "log_gasto_sp_pib": "gasto", "log_emendas": "emendas", "log_emendas_disc": "emendas"}


def icg(colunas):
    """Índice 0-100 de 2007-2026 com os pesos da RAP e reponderação dos componentes faltantes.
    Devolve também as cargas do componente principal de 2007-2026 (diagnóstico)."""
    Zs, _, _ = padronizar(X[colunas])
    pca, var = componente_principal(Zs)
    cargas = pd.Series({v: PESOS_RAP[EQUIVALENTE[v]] for v in colunas})
    disponivel = (Zs.notna() * cargas).sum(1)
    bruto = (Zs.fillna(0) * cargas).sum(1) * cargas.sum() / disponivel
    return suavizar(reescalar(bruto)), pca, var


print("=" * 90)
print(f"ICG RECONSTRUÍDO: {c.data.min():%m/%Y} a {c.data.max():%m/%Y} (régua de 2007-2026)")
print("=" * 90)

versoes, cargas, var = {}, {}, {}
for k, cols in VERSOES.items():
    versoes[k], cargas[k], var[k] = icg(cols)

print("\n1. Diagnóstico: cargas do 1º componente principal estimado com 2007-2026 (NÃO usadas como pesos):")
for k in VERSOES:
    txt = ", ".join(f"{ROTULOS[v]} {br(cargas[k][v], 3)}" for v in VERSOES[k])
    print(f"   {k:22s} {txt}; {br(var[k] * 100)}%")
print("   -> Em 2007-2026 os componentes não sobem e descem juntos, como em 1995-2013. Ministérios saem com")
print("      carga negativa: o número de pastas caiu (Temer, Bolsonaro) enquanto gasto e emendas subiam. Na")
print("      versão de duas variáveis a correlação é quase nula e o sinal fica indefinido. Usar essas cargas")
print("      faria 'mais ministérios' contar como 'governo mais barato'. Por isso o índice usa os pesos da RAP")
print("      (todos positivos, quase iguais: na prática, uma média dos componentes padronizados).")

ordem = [m for m, ini in MANDATOS if ini >= "2007"]
tab = pd.DataFrame({k: v.groupby(c.mandato).mean() for k, v in versoes.items()}).reindex(ordem)
tab.index.name = "mandato"
print("\n2. Médias por mandato (0 = mês mais barato e 100 = mais caro de 2007-2026, antes de suavizar):")
print(tab.round(1).to_string())
for k in VERSOES:
    r = tab[k].sort_values(ascending=False)
    print(f"   {k}: do mais caro ao mais barato -> " + ", ".join(f"{m} ({br(v)})" for m, v in r.items()))

d1 = c.mandato == "Dilma 1"
antes = d1 & (c.data.dt.year < ANO_IMPOSITIVA)
depois = d1 & (c.data.dt.year == ANO_IMPOSITIVA)
print(f"\n3. Dilma 1, 2011-2013 × {ANO_IMPOSITIVA} (primeiro ano de execução obrigatória):")
for k in VERSOES:
    print(f"   {k:22s} {br(versoes[k][antes].mean())} -> {br(versoes[k][depois].mean())}")
print("   -> Um ano só, sem grupo de comparação: é descrição, não efeito da regra.")

serie = c[["data", "mandato", "ministerios", "ministerios_aliados", "gasto", "gasto_sem_previdencia_pct_pib",
           "emendas", "emendas_discricionarias", "fonte_gasto", "fonte_emendas"]].copy()
for k, v in versoes.items():
    serie[COLUNA[k]] = v.round(2).values
serie["data"] = serie.data.dt.strftime("%Y-%m")
serie.to_csv(RESULTADOS / "icg_mensal.csv", index=False)

with open(RESULTADOS / "icg_medias_mandato.md", "w") as f:
    f.write(f"# ICG reconstruído por mandato, 01/2007 a {c.data.max():%m/%Y}\n\n")
    f.write("Régua de 2007-2026: 0 = mês mais barato, 100 = mês mais caro do período (antes da média móvel). "
            "Dilma 2 vai até abril de 2016; Lula 3, até novembro de 2026. Pesos da RAP:\n\n")
    for k in VERSOES:
        txt = ", ".join(f"{ROTULOS[v]} {br(PESOS_RAP[EQUIVALENTE[v]], 3)}" for v in VERSOES[k])
        f.write(f"- **{k}**: {txt}\n")
    f.write("\n" + tabela_md(tab.round(1)) + "\n")

# Figura 2: as quatro versões
cores = {"original": "#8c8c8c", "ajustado": "#1f4e79", "ajustado sem emendas": "#c55a11", "coalizão": "#548235"}
fig, ax = plt.subplots(figsize=(11, 5))
for k in VERSOES:
    ax.plot(c.data, versoes[k], color=cores[k], lw=1.4 if k == "original" else 2,
            ls="--" if k == "original" else "-", label=k)
ax.axvspan(pd.Timestamp(f"{ANO_IMPOSITIVA}-01-01"), c.data.max(), color="#f2f2f2", zorder=0)
ax.text(pd.Timestamp("2014-03-01"), 1, "execução obrigatória das emendas individuais (LDO 2014)", fontsize=8)
for nome, ini in MANDATOS:
    if ini < "2007":
        continue
    d0 = pd.Timestamp(ini)
    ax.axvline(d0, color="#dddddd", lw=0.8)
    ax.text(d0 + pd.Timedelta(days=50), 106 if nome != "Temer" else 100, nome, fontsize=8)
ax.set_ylim(-3, 110)
ax.set_ylabel("ICG (0 a 100, régua 2007-2026)")
ax.set_title(f"Índice de Custo de Governo reconstruído, 2007 a {c.data.max():%m/%Y}", loc="left")
ax.legend(loc="lower left", bbox_to_anchor=(0, 0.06), frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig2_icg_estendido.png", dpi=150)

# Figura 3: componentes padronizados, suavizados
fig, ax = plt.subplots(figsize=(11, 4.5))
cores3 = {"ministerios": "#1f4e79", "ministerios_aliados": "#9dc3e6", "log_gasto_sp_pib": "#548235",
          "log_emendas": "#c55a11", "log_emendas_disc": "#f4b183"}
Zs, _, _ = padronizar(X[list(cores3)])
for v, cor in cores3.items():
    ax.plot(c.data, suavizar(Zs[v]), color=cor, lw=1.8, label=ROTULOS[v])
ax.axhline(0, color="#999999", lw=0.8)
ax.set_ylabel("desvios-padrão (média de 2007-2026 = 0)")
ax.set_title("Componentes padronizados (z), média móvel 2x12", loc="left")
ax.legend(frameon=False, fontsize=8, ncol=2)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig3_componentes.png", dpi=150)
print("\nArquivos: resultados/icg_mensal.csv, icg_medias_mandato.md, fig2_icg_estendido.png, fig3_componentes.png")
