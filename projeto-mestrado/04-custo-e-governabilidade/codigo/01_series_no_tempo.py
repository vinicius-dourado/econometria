"""Passo 1: o jeito ingênuo, e por que ele engana.

Antes do painel, olhamos as duas séries agregadas: o apoio médio da base em cada mês e o ICG do mês.
Mostramos quatro armadilhas, uma por vez:
1. comparar governos (6 pontos) e chamar isso de efeito;
2. correlacionar duas séries com tendência no tempo (tendências no cap. 10 do Wooldridge; regressão espúria no cap. 18);
3. usar o ICG com média móvel centrada, que mistura meses futuros no mês de hoje;
4. confiar no erro-padrão de MQO quando os resíduos de meses vizinhos se parecem (autocorrelação).

Saídas: resultados/fig1_apoio_e_custo.png, resultados/tab1_governos.md
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import comum
from comum import br, leia, titulo

d = comum.base_analise(so_base=True)
c = comum.carregar_custo()

# série mensal: média do apoio entre os deputados da base (cada deputado pesa igual)
s = (d.groupby("mes").agg(apoio=("apoio", "mean"), deputados=("apoio", "size"),
                          votacoes=("votacoes_no_mes", "first"))
     .reset_index().merge(c, on="mes", how="left"))
s = s[s.deputados >= 20].reset_index(drop=True)   # meses com pouca gente na base ficam fora (ruído)
s["t"] = np.arange(len(s))

# ------------------------------------------------------------------ 1. entre governos
titulo("1. ENTRE GOVERNOS: APOIO DA BASE × ICG MÉDIO DO MANDATO")
tab = (s.groupby("mandato").agg(apoio_base=("apoio", "mean"), icg_ajustado=("icg_ajustado_mm", "mean"),
                                icg_coalizao=("icg_coalizao_mm", "mean"), meses=("apoio", "size"))
       .reindex(comum.MANDATOS))
print(tab.round(1).to_string())
r = tab["apoio_base"].corr(tab["icg_ajustado"])
print(f"\nCorrelação entre as 6 médias (apoio da base × ICG ajustado): {br(r)}")
leia(f"Os governos mais caros NÃO tiveram a base mais fiel: a correlação é {br(r)}. Temer e Bolsonaro "
     "custaram menos e tiveram a base votando com o governo em 93-94% das vezes; Lula 3 e Dilma 1, os mais "
     "caros, ficaram em 83-85%. Mas são 6 pontos, cada um com seu presidente, sua agenda e sua conjuntura: não dá "
     "para separar o custo de todo o resto. Uma leitura possível é a causalidade ao contrário: governo com "
     "base indócil PAGA MAIS para tentar segurá-la, e o custo alto é sintoma, não remédio.")
t = tab.copy()
t.index.name = "governo"
t = t.rename(columns={"apoio_base": "apoio da base (%)", "icg_ajustado": "ICG ajustado (0-100)",
                      "icg_coalizao": "ICG coalizão (0-100)"})
for col in t.columns[:3]:
    t[col] = t[col].map(lambda x: br(x, 1))
(comum.RESULTADOS / "tab1_governos.md").write_text(
    "# Apoio médio da base e ICG médio, por governo\n\n" + comum.tabela_md(t) +
    f"\n\nCorrelação entre as médias (apoio × ICG ajustado): {br(r)}. Seis pontos: descrição, não efeito.\n")

# ------------------------------------------------------------------ 2 e 3. séries no tempo
titulo("2. SÉRIE MENSAL: APOIO DA BASE (%) SOBRE O ICG (em desvios-padrão)")
print(f"{len(s)} meses com pelo menos 20 deputados da base votando.\n")
modelos = {
    "a) ICG com média móvel, MQO": ("apoio ~ icg_ajustado_mm_z", None),
    "a') = a, EP de Newey-West (6 meses)": ("apoio ~ icg_ajustado_mm_z", 6),
    "b) ICG do mês (sem média móvel)": ("apoio ~ icg_ajustado", None),
    "c) + tendência linear": ("apoio ~ icg_ajustado + t", None),
    "d) + efeito fixo de governo": ("apoio ~ icg_ajustado + C(mandato)", None),
    "e) = d, EP de Newey-West (6 meses)": ("apoio ~ icg_ajustado + C(mandato)", 6),
}
res = {}
NW_A = "a') = a, EP de Newey-West (6 meses)"
for nome, (f, lags) in modelos.items():
    m = smf.ols(f, data=s).fit() if lags is None else smf.ols(f, data=s).fit(cov_type="HAC",
                                                                             cov_kwds={"maxlags": lags})
    x = "icg_ajustado_mm_z" if "mm" in f else "icg_ajustado"
    res[nome] = (m.params[x], m.bse[x], m.pvalues[x])
    print(comum.linha_coef(nome, *res[nome]))
leia(f"(a) Com a série suavizada, cada desvio-padrão a mais de ICG vem com {br(res['a) ICG com média móvel, MQO'][0], 1)} "
     "p.p. de apoio da base. Mas o índice suavizado de um mês carrega os 6 meses seguintes (a média móvel é "
     "centrada): ele mede em parte o FUTURO do custo. E as duas séries têm tendência própria. (a') mostra que o "
     f"erro-padrão de Newey-West fica em {br(res[NW_A][1], 2)}: aqui o problema não é a precisão, é o que se está medindo.")
leia(f"(b) Sem a média móvel o coeficiente encolhe para {br(res['b) ICG do mês (sem média móvel)'][0], 1)} p.p.")
leia(f"(d) Comparando só meses do MESMO governo, fica {br(res['d) + efeito fixo de governo'][0], 1)} p.p. "
     f"(EP {br(res['d) + efeito fixo de governo'][1], 1)}).")
ep_mqo, ep_nw = res["d) + efeito fixo de governo"][1], res["e) = d, EP de Newey-West (6 meses)"][1]
leia(f"(e) O erro-padrão de Newey-West, que admite que meses vizinhos se parecem, é {br(ep_nw, 2)}, contra "
     f"{br(ep_mqo, 2)} no MQO. Quase igual: nesta série o apoio mensal da base oscila muito de um mês para o "
     "outro (depende de quais votações houve), então a autocorrelação dos resíduos é fraca. Não é regra: confira "
     "sempre.")

titulo("3. A MESMA CONTA EM PRIMEIRAS DIFERENÇAS (variação de um mês para o outro)")
s["d_apoio"] = s["apoio"].diff()
s["d_icg"] = s["icg_ajustado"].diff()
mesmo_gov = s["mandato"].eq(s["mandato"].shift())
m = smf.ols("d_apoio ~ d_icg", data=s[mesmo_gov]).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
print(comum.linha_coef("Δapoio sobre ΔICG (mesmo governo)", m.params["d_icg"], m.bse["d_icg"], m.pvalues["d_icg"]))
leia(f"Diferenciar tira a tendência: pergunta se, no mês em que o custo SOBE, o apoio também sobe. O sinal "
     f"vira positivo ({br(m.params['d_icg'], 1)} p.p. por desvio-padrão de variação), mas o intervalo de 95% "
     "inclui o zero. Os níveis (d) e as variações apontam em sentidos opostos e nenhum é preciso: a série não "
     "sustenta relação dentro do governo. E a média agregada mistura deputados que entram e saem da base; o "
     "passo 2 acompanha cada deputado.")

# ------------------------------------------------------------------ figura
fig, ax1 = plt.subplots(figsize=(11, 4.8))
cheia = c[["mes"]].merge(s[["mes", "apoio"]], on="mes", how="left")   # meses sem dado ficam em branco
ax1.plot(cheia.mes, cheia.apoio.rolling(3, center=True, min_periods=2).mean(), color="#1f4e79", lw=1.8,
         label="apoio da base ao governo (%, média de 3 meses; falhas = recesso ou < 20 deputados da base)")
ax1.set_ylabel("apoio da base (% das votações)", color="#1f4e79")
ax2 = ax1.twinx()
ax2.plot(c.mes, c.icg_ajustado_mm, color="#c55a11", lw=1.8, label="ICG ajustado (0-100, pasta 03)")
ax2.set_ylabel("ICG ajustado (0 a 100)", color="#c55a11")
for gov, ini in [("Dilma 1", "2011-01"), ("Dilma 2", "2015-01"), ("Temer", "2016-05"), ("Bolsonaro", "2019-01"),
                 ("Lula 3", "2023-01")]:
    ax1.axvline(pd.Timestamp(ini), color="#999", lw=0.8, ls=":")
    ax1.text(pd.Timestamp(ini), ax1.get_ylim()[0] + 1, " " + gov, fontsize=8, color="#555")
ax1.set_title("Apoio da base ao governo e custo de governo, 2007-2026")
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, fontsize=8, frameon=False)
for a in (ax1, ax2):
    a.spines["top"].set_visible(False)
fig.tight_layout()
fig.savefig(comum.RESULTADOS / "fig1_apoio_e_custo.png", dpi=150)
print("\nFigura: resultados/fig1_apoio_e_custo.png")
