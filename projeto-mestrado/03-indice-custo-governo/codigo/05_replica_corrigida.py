"""Passo 5: a réplica de 1995-2013 com as emendas consertadas.

A planilha dos autores junta três fontes de emendas, com conceitos diferentes:
- 1997-2005: a coluna `indamd` ("emendas individuais executadas no ano"), repetida em `tot_amen`;
- 2006-2017: a soma das colunas por partido (`PMDB_amen`, `PT_amen`...), "valor liquidado";
- a aba `emendas_mens` (de onde vem a coluna mensal) e a aba `emendas` (totais anuais por partido, 2002-2011).
Os problemas ficam em 1995-2005. Aqui cada um é tratado com uma regra explícita e conferido contra uma fonte de
fora: a monografia de André Luís de Jesus (Câmara dos Deputados, 2007), que tabula a execução das emendas
individuais de 1999 a 2006 a partir da base do Prodasem, em valores nominais
([`insumos/emendas_executadas_jesus2007.csv`](../insumos/emendas_executadas_jesus2007.csv)).

Correções:
1. fev/1999 a dez/2001: dividir por 1.000 (a coluna mensal é exatamente 1.000 vezes a aba de origem);
2. jan/2001: R$ 3,9 mil depois da divisão, contra pelo menos R$ 20 milhões em qualquer outro mês de 1997-2013:
   faltante;
3. 2002-2005: os valores da planilha não têm conserto (18 a 87 vezes o total da fonte externa, sem fator
   único). Usamos o total anual de Jesus (2007), deflacionado pelo IPCA, vezes a razão média planilha/Jesus nos
   anos em que as duas existem e a planilha está boa (1999-2001 e 2006: 1,25), distribuído nos meses pelo
   perfil médio dos anos bons (dezembro concentra 18% do ano);
4. 1995-1996: sem fonte; faltante. O índice desses meses usa só ministérios e gasto, com os pesos reescalados.

Saídas: resultados/replica_corrigida.md, resultados/fig4_replica_corrigida.png, dados/emendas_corrigidas.parquet
"""
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comum import (DADOS, INSUMOS, RESULTADOS, PESOS_RAP, VARIANCIA_RAP, MEDIAS_RAP, INICIO_BASE, FIM_BASE,
                   padronizar, componente_principal, reescalar, suavizar, deflator_ipca, br, tabela_md)

warnings.filterwarnings("ignore")

c = pd.read_parquet(DADOS / "componentes_autores.parquet")
ano, mes = c.data.dt.year, c.data.dt.month
print("=" * 90)
print("RÉPLICA DO ICG 1995-2013 COM AS EMENDAS CONSERTADAS")
print("=" * 90)

# Fonte externa, em reais de 2014 (fator médio do ano)
jesus = pd.read_csv(INSUMOS / "emendas_executadas_jesus2007.csv").set_index("ano").valor_nominal_reais
fator_ano = pd.Series(deflator_ipca(c.data).values, index=c.index).groupby(ano).mean()
jesus_real = jesus * fator_ano.reindex(jesus.index)

# 1. Divisão por 1.000 e jan/2001
e = c.emendas.copy()
e[(c.data >= "1999-02-01") & (c.data <= "2001-12-01")] /= 1000
jan01 = e[c.data == "2001-01-01"].iloc[0]
e[c.data == "2001-01-01"] = np.nan
anual = e.groupby(ano).sum(min_count=1)

print("\n1. Emendas por ano: planilha (depois da divisão por 1.000) × Jesus (2007), R$ bi de 2014")
print(f"   {'ano':5s} {'planilha':>9s} {'Jesus':>7s} {'razão':>6s}")
for a in jesus.index:
    print(f"   {a:<5d} {br(anual[a] / 1e9, 2):>9s} {br(jesus_real[a] / 1e9, 2):>7s} {br(anual[a] / jesus_real[a], 2):>6s}")
anos_bons = [1999, 2000, 2001, 2006]
razao = anual[anos_bons].sum() / jesus_real[anos_bons].sum()
print(f"   -> Em 1999-2001 e 2006 as duas fontes ficam perto (razão de 0,94 a 1,48; média {br(razao, 2)}): a divisão")
print("      por 1.000 está certa e a planilha mede o mesmo que a fonte externa, com uma diferença de nível")
print("      (a monografia só conta emendas com beneficiário identificado). Em 2002-2005 a planilha dá 18 a 87")
print("      vezes a fonte externa, sem um fator comum: não há conserto, só substituição.")
print(f"   -> Jan/2001: R$ {br(jan01, 0)} depois da divisão. Nenhum outro mês de 1997-2013 tem menos de R$ 20 mi:")
print("      tratamos como faltante (no log, esse mês sozinho viraria o mínimo da escala 0-100).")

# Segunda fonte: bases de execução da Câmara (passo 0, 00_emendas_camara.py), anual, 2002-2017
cam = pd.read_csv(INSUMOS / "emendas_individuais_camara_anual.csv").set_index("ano")
for col in ["emendas_na_lei", "pago_no_ano", "restos_a_pagar_pagos"]:
    cam[col + "_r"] = cam[col] * 1e6 * fator_ano.reindex(cam.index)
cam["pago_total_r"] = cam.pago_no_ano_r + cam.restos_a_pagar_pagos_r.fillna(0)
print("\n1b. Segunda fonte: bases de execução da Câmara (R$ bi de 2014)")
print(f"   {'ano':5s} {'planilha':>9s} {'emendas na lei':>15s} {'pago (ano + restos)':>20s}")
for a in range(2002, 2014):
    print(f"   {a:<5d} {br(anual[a] / 1e9, 2):>9s} {br(cam.loc[a, 'emendas_na_lei_r'] / 1e9, 2):>15s} "
          f"{br(cam.loc[a, 'pago_total_r'] / 1e9, 2):>20s}")
print("   -> 'Emendas na lei' é o teto: tudo o que os parlamentares conseguiram pôr no orçamento. Em 2002-2005 a")
print("      planilha dá de 8 a 18 vezes esse teto, o que é impossível: confirma que esses anos estão errados.")
print("   -> De 2006 a 2013 a planilha fica entre 30% e 70% do pago total da Câmara: anda junto (correlação de")
print("      0,6 no log), mas mede menos (ela soma só 16 partidos).")
print("   -> Em 2006, o pago total da Câmara (R$ 0,86 bi) fica perto do de Jesus (R$ 0,79 bi): as duas fontes")
print("      medem a mesma coisa (pago no ano mais restos a pagar). Em 2002-2004 a Câmara não serve para")
print("      substituir: faltam os bancos de 1999-2001 para atribuir os restos a pagar, e o de 2003 é de abril.")

# Hipótese descartada: a coluna seria acumulada no ano em 1999-2005
dez = e[(mes == 12) & ano.between(1999, 2001)].groupby(ano[(mes == 12) & ano.between(1999, 2001)]).sum()
print("\n2. Hipótese descartada: valores acumulados no ano. Em 1999-2002 a coluna quase não cai de um mês para")
print("   o outro, como uma soma acumulada. Se fosse, o total do ano seria o valor de dezembro:")
print("   " + ", ".join(f"{a}: R$ {br(dez[a] / 1e9, 2)} bi" for a in dez.index) +
      " contra " + ", ".join(f"R$ {br(jesus_real[a] / 1e9, 2)} bi" for a in dez.index) + " na fonte externa.")
print("   -> Dez vezes menos que a fonte externa: a coluna é de fluxo mensal, não acumulada.")

# 3. 2002-2005 pela fonte externa, com o perfil mensal dos anos bons
bons = ano.isin([1997, 1998, 1999, 2000, 2001] + list(range(2006, 2014))) & e.notna()
perfil = (e[bons] / e[bons].groupby(ano[bons]).transform("sum")).groupby(mes[bons]).mean()
perfil /= perfil.sum()
for a in range(2002, 2006):
    m = ano == a
    e[m] = jesus_real[a] * razao * perfil.reindex(mes[m]).values
print("\n3. Perfil mensal médio dos anos bons (parte do ano em cada mês):")
print("   " + " ".join(f"{br(v * 100, 1)}%" for v in perfil.values))
print("   Emendas corrigidas por ano (R$ bi de 2014): " +
      ", ".join(f"{a}: {br(v / 1e9, 2)}" for a, v in e.groupby(ano).sum(min_count=1).loc[1997:2013].items()))
print("   -> 2003 é baixo de verdade (R$ 159 mi nominais na fonte externa): o primeiro ano de Lula contingenciou")
print("      as emendas.")
pd.DataFrame({"data": c.data, "emendas_corrigidas": e}).to_parquet(DADOS / "emendas_corrigidas.parquet")

# 4. O índice
base = (c.data >= INICIO_BASE) & (c.data <= FIM_BASE + "-01")
cb = c[base].reset_index(drop=True)


def icg(emendas, pesos=PESOS_RAP):
    Z = pd.DataFrame({"ministerios": cb.ministerios, "gasto": np.log(cb.gasto), "emendas": np.log(emendas)})
    Zs, _, _ = padronizar(Z)
    cargas, var = componente_principal(Zs.dropna())
    w = pd.Series(pesos)
    bruto = (Zs.fillna(0) * w).sum(1) * w.sum() / (Zs.notna() * w).sum(1)
    return suavizar(reescalar(bruto)), cargas, var


bruta = cb.emendas.where(cb.data >= "1997-01-01")
e_b = e[base].reset_index(drop=True)
so_div = bruta.copy()
so_div[(cb.data >= "1999-02-01") & (cb.data <= "2001-12-01")] /= 1000
so_div[cb.data == "2001-01-01"] = np.nan
versoes = {
    "planilha sem consertos": icg(bruta),
    "só a divisão por 1.000": icg(so_div),
    "corrigida (principal)": icg(e_b),
    "2002-2005 faltante": icg(so_div.where(~cb.data.dt.year.between(2002, 2005))),
}
print("\n4. Cargas do componente principal estimadas com cada versão (RAP: 0,619 / 0,608 / 0,497; 70,8%):")
for k, (_, car, var) in versoes.items():
    print(f"   {k:24s} ministérios {br(car['ministerios'], 3)}, gasto {br(car['gasto'], 3)}, "
          f"emendas {br(car['emendas'], 3)}; {br(var * 100)}%")
print("   -> Com as emendas consertadas, a carga das emendas fica POSITIVA (0,37), como na RAP, mas menor:")
print("      o sinal negativo vinha do erro de unidade. Só com a divisão por 1.000 (2002-2005 ainda inflados) a")
print("      carga cai para perto de zero: os anos inflados não andam junto com ministérios e gasto.")

tab = pd.DataFrame({k: v[0].groupby(cb.mandato).mean() for k, v in versoes.items()}).reindex(list(MEDIAS_RAP))
tab.insert(0, "publicado na RAP", pd.Series(MEDIAS_RAP))
tab.index.name = "mandato"
eqm = {k: np.sqrt(((tab[k] - tab["publicado na RAP"]) ** 2).mean()) for k in versoes}
print("\n5. Médias por mandato, pesos da RAP (0 a 100):")
print(tab.round(1).to_string())
print("   Distância média ao publicado (raiz do erro quadrático médio): " +
      "; ".join(f"{k} {br(v)}" for k, v in eqm.items()))
print("   -> Na versão corrigida, FHC 2, Lula 2 e Dilma 1 ficam a 1,5 ponto do artigo. FHC 1 fica 5 acima")
print("      (1995-96 sem emendas) e Lula 1 fica 13 abaixo: com a fonte externa, 2003 tem pouca emenda.")
print("   -> A versão mais perto das médias publicadas é 'só a divisão por 1.000', que mantém 2002-2005")
print("      inflados: Lula 1 sobe para perto de 63. Isso sugere que o artigo usou emendas de 1999-2001 na")
print("      unidade certa e as de 2002-2005 com o erro. Mas as cargas publicadas (emendas 0,497) não saem")
print("      dessa versão (0,03): nenhuma versão reproduz ao mesmo tempo as médias e as cargas do artigo.")

# 6. Que emendas os autores usaram? Correlação com a série mensal deles (ICG_scores.rds, 2022)
aut = pd.read_parquet(DADOS / "icg_autores.parquet").set_index("data").icg_autores.reindex(cb.data).values
ok = ~np.isnan(aut)
corr_aut = {k: np.corrcoef(v[0].values[ok], aut[ok])[0, 1] for k, v in versoes.items()}
print("\n6. Correlação mês a mês com o ICG que os autores publicaram em 2022 (1995-2013):")
for k, r in corr_aut.items():
    print(f"   {k:24s} {br(r, 3)}")
print("   -> A série dos autores anda quase igual (0,97) à versão 'só a divisão por 1.000'. É mais um indício")
print("      de que eles tinham 1999-2001 na unidade certa e usaram 2002-2005 inflados. Os arquivos do")
print("      Dataverse (planilha, escores, script R e govs_LA.rds) não trazem outra série de emendas: o script")
print("      só lê os escores prontos, e govs_LA.rds é a ideologia de governos latino-americanos da figura 1.")

with open(RESULTADOS / "replica_corrigida.md", "w") as f:
    f.write("# Réplica do ICG (RAP 2017), 1995-2013, com as emendas consertadas\n\n")
    f.write("Pesos da RAP; meses sem emendas (1995-1996, jan/2001) usam só ministérios e gasto, com os pesos "
            "reescalados. 2002-2005: total anual de Jesus (2007), deflacionado, vezes a razão média "
            f"planilha/Jesus de 1999-2001 e 2006 ({br(razao, 2)}), distribuído pelo perfil mensal dos anos bons.\n\n")
    for k, (_, car, var) in versoes.items():
        f.write(f"- **{k}**: cargas estimadas {br(car['ministerios'], 3)} / {br(car['gasto'], 3)} / "
                f"{br(car['emendas'], 3)} ({br(var * 100)}% da variância); distância ao publicado {br(eqm[k])}; "
                f"correlação com a série dos autores de 2022 {br(corr_aut[k], 3)}\n")
    f.write("\n" + tabela_md(tab.round(1)) + "\n")

fig, ax = plt.subplots(figsize=(10, 4.5))
cores = {"planilha sem consertos": "#999999", "só a divisão por 1.000": "#7f7f7f", "corrigida (principal)": "#1f4e79", "2002-2005 faltante": "#c55a11"}
for k, (v, _, _) in versoes.items():
    ax.plot(cb.data, v, color=cores[k], lw=2 if "principal" in k else 1.3, ls="-" if "principal" in k else "--",
            label=k)
for nome, ini in [("FHC 1", "1995"), ("FHC 2", "1999"), ("Lula 1", "2003"), ("Lula 2", "2007"), ("Dilma 1", "2011")]:
    d0 = pd.Timestamp(ini)
    ax.axvline(d0, color="#dddddd", lw=0.8)
    ax.text(d0 + pd.Timedelta(days=120), 102, f"{nome}\nRAP: {br(MEDIAS_RAP[nome])}", fontsize=8, va="bottom")
ax.set_ylim(0, 118)
ax.set_ylabel("ICG (0 a 100)")
ax.set_title("ICG 1995-2013: planilha dos autores × emendas consertadas", loc="left")
ax.legend(loc="lower right", fontsize=8, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RESULTADOS / "fig4_replica_corrigida.png", dpi=150)
print("\nArquivos: resultados/replica_corrigida.md, fig4_replica_corrigida.png, dados/emendas_corrigidas.parquet")
