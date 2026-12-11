"""Capítulo 3 do Wooldridge, seção 3.3: viés de variável omitida.

Cada lição imprime um resultado e, logo abaixo (linhas que começam com "->"),
o que ele quer dizer. Leia junto com a parte 4 do GUIA.md.

Uso: python codigo/03_vies_variavel_omitida.py
"""
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.formula.api as smf

from comum import RESULTADOS, br, carregar, leia, pct, titulo

# ---------------------------------------------------------------------------
titulo("Lição 4.1. O retorno da educação muda quando controlamos pelo QI (base WAGE2)")
d = carregar("wage2")
curta = smf.ols("lwage ~ educ", data=d).fit()
longa = smf.ols("lwage ~ educ + IQ", data=d).fit()
aux = smf.ols("IQ ~ educ", data=d).fit()
b_curta, b_longa, b_iq, delta = curta.params["educ"], longa.params["educ"], longa.params["IQ"], aux.params["educ"]
print(f"Homens: {len(d)}. QI médio {br(d.IQ.mean(), 1)}, educação média {br(d.educ.mean(), 1)} anos")
print(f"Regressão curta  (sem QI): log(salário) = {br(curta.params['Intercept'], 3)} + {br(b_curta, 4)} educ")
print(f"Regressão longa  (com QI): log(salário) = {br(longa.params['Intercept'], 3)} + {br(b_longa, 4)} educ + {br(b_iq, 4)} IQ")
leia(f"Sem o QI, cada ano de estudo parece valer {pct(b_curta)} a mais de salário. Comparando homens com o")
leia(f"MESMO QI, vale {pct(b_longa)}. Cerca de {pct(1 - b_longa / b_curta, 0)} do 'efeito' da educação desaparece.")
leia(f"QI: com a mesma educação, 10 pontos a mais de QI estão associados a um salário {pct(10 * b_iq)} maior.")
leia("O QI aqui faz o papel de 'habilidade', algo que afeta o salário E anda junto com a educação.")

# ---------------------------------------------------------------------------
titulo("Lição 4.2. A fórmula do viés: curta = longa + (efeito da omitida) × (relação com x)")
print(f"Regressão auxiliar: IQ = {br(aux.params['Intercept'], 2)} + {br(delta, 3)} educ")
leia(f"Cada ano de estudo a mais anda junto com {br(delta, 2)} pontos de QI a mais, em média.")
print(f"\nFórmula:  curta = longa + (coef. do IQ) × (coef. da auxiliar)")
print(f"          {br(b_curta, 4)} = {br(b_longa, 4)} + {br(b_iq, 4)} × {br(delta, 3)} = {br(b_longa, 4)} + {br(b_iq * delta, 4)} = {br(b_longa + b_iq * delta, 4)}")
leia("A conta fecha exatamente. A diferença entre a regressão curta e a longa é o produto de duas coisas:")
leia(f"(1) quanto a variável omitida afeta y ({br(b_iq, 4)}, positivo) e (2) quanto ela anda junto com x ({br(delta, 2)}, positivo).")
leia(f"Positivo × positivo = viés para CIMA: a regressão curta superestima o retorno da educação em {br(100 * b_iq * delta, 1)} pontos")
leia("percentuais, porque credita à educação parte do salário que vem da habilidade.")
leia("Se qualquer um dos dois fatores fosse zero, não haveria viés. Omitir uma variável só atrapalha se ela")
leia("afeta y E está correlacionada com x.")

# ---------------------------------------------------------------------------
titulo("Lição 4.3. Simulação: sabemos a verdade e vemos o viés aparecer")
rng = np.random.default_rng(42)
EFEITO_EDUC, EFEITO_HAB, N, REP = 0.05, 0.10, 500, 1000
curtas, longas, com_irrelevante, so_relevante = [], [], [], []
for _ in range(REP):
    hab = rng.normal(0, 1, N)                       # habilidade, que na vida real não observamos
    educ = 12 + 2 * hab + rng.normal(0, 2, N)       # mais habilidade -> mais estudo
    irrelevante = 0.8 * educ + rng.normal(0, 1, N)  # anda junto com educ, mas NÃO afeta o salário
    lw = 1 + EFEITO_EDUC * educ + EFEITO_HAB * hab + rng.normal(0, 0.4, N)
    X_curta = np.column_stack([np.ones(N), educ])
    X_longa = np.column_stack([np.ones(N), educ, hab])
    X_irrel = np.column_stack([np.ones(N), educ, hab, irrelevante])
    curtas.append(np.linalg.lstsq(X_curta, lw, rcond=None)[0][1])
    longas.append(np.linalg.lstsq(X_longa, lw, rcond=None)[0][1])
    com_irrelevante.append(np.linalg.lstsq(X_irrel, lw, rcond=None)[0][1])
curtas, longas, com_irrelevante = map(np.array, (curtas, longas, com_irrelevante))
# viés previsto: efeito da habilidade × (cov(educ, hab) / var(educ)) = 0,10 × 2 / (4 + 4)
vies_previsto = EFEITO_HAB * 2 / (2 ** 2 + 2 ** 2)
print(f"Efeito verdadeiro de educ: {br(EFEITO_EDUC, 3)}  (que nós mesmos escolhemos ao criar os dados)")
print(f"Média das estimativas SEM habilidade (curta): {br(curtas.mean(), 4)}   viés: {br(curtas.mean() - EFEITO_EDUC, 4)}")
print(f"Viés previsto pela fórmula:                    {br(vies_previsto, 4)}")
print(f"Média das estimativas COM habilidade (longa): {br(longas.mean(), 4)}   viés: {br(longas.mean() - EFEITO_EDUC, 4)}")
leia(f"Sem a habilidade, o MQO erra SEMPRE para cima: a média de {REP} amostras é {br(curtas.mean(), 3)}, não {br(EFEITO_EDUC, 2)}.")
leia(f"O erro é de {br(curtas.mean() - EFEITO_EDUC, 3)}, metade do efeito verdadeiro, e é exatamente o que a fórmula previa.")
leia("Mais amostras ou amostras maiores NÃO resolvem: o viés continua lá. Só incluir a variável omitida resolve")
leia("(ou outra estratégia, como as variáveis instrumentais do cap. 15).")

print(f"\nIncluindo também uma variável IRRELEVANTE (correlacionada com educ, sem efeito no salário):")
print(f"  média das estimativas: {br(com_irrelevante.mean(), 4)}   desvio-padrão: {br(com_irrelevante.std(), 4)}")
print(f"  sem a irrelevante:     {br(longas.mean(), 4)}   desvio-padrão: {br(longas.std(), 4)}")
leia("Incluir uma variável que não importa NÃO cria viés: a média continua no valor verdadeiro.")
leia(f"Mas o desvio-padrão sobe de {br(longas.std(), 4)} para {br(com_irrelevante.std(), 4)}: as estimativas ficam mais imprecisas,")
leia("porque a variável inútil 'rouba' parte da variação de educ (multicolinearidade, Lição 3.5).")
leia("Resumo: omitir variável relevante -> viés; incluir variável irrelevante -> mais variância, sem viés.")

fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(curtas, bins=40, alpha=0.7, label="sem habilidade (regressão curta)")
ax.hist(longas, bins=40, alpha=0.7, label="com habilidade (regressão longa)")
ax.axvline(EFEITO_EDUC, color="black", lw=2, label=f"efeito verdadeiro = {br(EFEITO_EDUC, 2)}")
ax.set_xlabel("Coeficiente de educ estimado em cada amostra")
ax.set_ylabel("Número de amostras")
ax.set_title("Omitir a habilidade desloca TODAS as estimativas para a direita")
ax.legend()
fig.tight_layout()
fig.savefig(RESULTADOS / "fig3_vies_variavel_omitida.png", dpi=150)
print("Figura salva em resultados/fig3_vies_variavel_omitida.png")
