"""Passo 3: componente por componente.

O índice soma coisas diferentes: pastas (ministérios), dinheiro dos ministérios (gasto) e emendas. Um efeito de
uma moeda pode ser anulado por outra na soma. Aqui cada componente entra sozinho e depois todos juntos, na
especificação 4 do passo 2 (efeito fixo de deputado × governo, mês do ano, ano de eleição). Depois, uma
robustez com tendência linear própria de cada governo (o apoio da base costuma cair ao longo do mandato,
e qualquer componente que também ande com o tempo dentro do governo pegaria essa queda).

Unidades: cada componente entra em escore z (1 = um desvio-padrão em 2007-2026), para os coeficientes serem
comparáveis entre si, e também é traduzido para a unidade natural (1 ministério; 10% a mais de gasto ou emendas).

Saídas: resultados/tab3_componentes.md, resultados/fig2_componentes.png
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import comum
from comum import br, coef, feols, leia, titulo

b = comum.base_analise(so_base=True)
c = comum.carregar_custo()
b["t"] = (b.mes.dt.year - 2007) * 12 + b.mes.dt.month   # meses desde jan/2007, para as tendências
DP = {k: c[k].std() for k in comum.COMPONENTES}
for k in comum.COMPONENTES:
    b[k + "_z"] = (b[k] - c[k].mean()) / DP[k]

F = "apoio ~ {x} + ano_eleicao{extra} | deputado_id^governo + mes_do_ano"
TENDENCIA = " + i(governo, t)"


def natural(k, b_z):
    """Traduz o coeficiente por DP para a unidade natural do componente."""
    por_unidade = b_z / DP[k]
    if k.startswith("ministerios"):
        return f"{br(por_unidade, 2)} p.p. por ministério a mais"
    return f"{br(por_unidade * np.log(1.1), 2)} p.p. para 10% a mais"


titulo("1. UM COMPONENTE DE CADA VEZ (em DP; EF deputado × governo)")
linhas = []
for k, nome in comum.COMPONENTES.items():
    x = k + "_z"
    r = coef(feols(F.format(x=x, extra=""), b), x)
    rt = coef(feols(F.format(x=x, extra=TENDENCIA), b), x)
    print(comum.linha_coef(nome, *r[:3]))
    print(comum.linha_coef("   + tendência por governo", *rt[:3]))
    print(f"     ({natural(k, r[0])}; DP do componente = {br(DP[k], 2)}; n = {br(r[3], 0)})")
    linhas.append((nome, r, rt))

leia("Só os MINISTÉRIOS aparecem com coeficiente grande e 'significativo' sem tendência, e com sinal NEGATIVO: "
     "mais pastas no mesmo governo, base menos fiel. Com a tendência de cada governo ele encolhe e perde a "
     "significância. Gasto, emendas individuais e emendas discricionárias: nada distinguível de zero.")

titulo("2. DE ONDE VEM O COEFICIENTE DOS MINISTÉRIOS: AS MUDANÇAS DENTRO DE CADA GOVERNO")
mud = c[c.ministerios.diff().fillna(0).ne(0) & c.mandato.eq(c.mandato.shift())]
for _, r in mud.iterrows():
    antes = c.loc[c.mes < r.mes, "ministerios"].iloc[-1]
    print(f"  {r.mes:%m/%Y}  {r.mandato:10s} {int(antes)} -> {int(r.ministerios)} ministérios "
          f"(aliados: {int(r.ministerios_aliados)})")
leia(f"São {len(mud)} mudanças em 20 anos. O efeito fixo de deputado × governo faz o coeficiente vir só delas: "
     "compara meses antes e depois de cada reforma ministerial, no mesmo governo. Poucas, e coincidindo com "
     "outras coisas (a de 04/2013 veio antes das manifestações de junho; a de 10/2015 é a reforma de Dilma 2 "
     "em plena crise; a de 10/2017 veio depois das denúncias contra Temer). Com tão poucos eventos, um "
     "coeficiente 'significativo' pode ser coincidência de calendário, e é isso que a tendência por governo "
     "sugere.")

titulo("3. TODOS JUNTOS (sem as emendas discricionárias, que faltam em 2014-2016)")
xs = [k + "_z" for k in comum.COMPONENTES if k != "log_emendas_disc"]
for extra, rot in (("", "sem tendência"), (TENDENCIA, "com tendência por governo")):
    m = feols("apoio ~ " + " + ".join(xs) + " + ano_eleicao" + extra + " | deputado_id^governo + mes_do_ano", b)
    print(f"  [{rot}]")
    for x in xs:
        print(comum.linha_coef("  " + comum.COMPONENTES[x[:-2]], *coef(m, x)[:3]))
leia("Juntos, ministérios e ministérios de aliados se separam: com o total de pastas fixo, trocar uma pasta "
     "de ministro sem partido (ou do partido do presidente) por um aliado vem com sinal positivo, mas impreciso; "
     "com a tendência por governo, nada se sustenta.")

# tabela
t = pd.DataFrame([(n, br(r[0], 2), br(r[1], 2), br(r[2], 3), br(rt[0], 2), br(rt[1], 2), br(rt[2], 3), r[3])
                  for n, r, rt in linhas],
                 columns=["componente", "coef (p.p. por DP)", "EP", "p", "coef c/ tendência", "EP ", "p ", "n"])
(comum.RESULTADOS / "tab3_componentes.md").write_text(
    "# Apoio da base e cada componente do custo de governo\n\n"
    "Um componente por regressão. EF de deputado × governo, mês do ano, ano de eleição; à direita, com tendência "
    "linear própria de cada governo. Erros-padrão agrupados por deputado e por mês.\n\n"
    + comum.tabela_md(t.set_index("componente")) + "\n")

# figura: coeficientes com IC
fig, ax = plt.subplots(figsize=(8, 3.8))
ys = np.arange(len(linhas))[::-1]
for desloc, idx, cor, rot in ((0.15, 1, "#1f4e79", "EF deputado × governo"),
                              (-0.15, 2, "#c55a11", "+ tendência por governo")):
    bs = np.array([l[idx][0] for l in linhas])
    es = np.array([l[idx][1] for l in linhas])
    ax.errorbar(bs, ys + desloc, xerr=1.96 * es, fmt="o", color=cor, capsize=3, label=rot)
ax.axvline(0, color="#999", lw=0.8)
ax.set_yticks(ys, [l[0] for l in linhas])
ax.set_xlabel("p.p. de apoio da base por 1 DP a mais do componente (IC de 95%)")
ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(comum.RESULTADOS / "fig2_componentes.png", dpi=150)
print("\nTabela: resultados/tab3_componentes.md; figura: resultados/fig2_componentes.png")
