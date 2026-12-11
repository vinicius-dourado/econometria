"""Capítulo 3 do Wooldridge: regressão múltipla.

Cada lição imprime um resultado e, logo abaixo (linhas que começam com "->"),
o que ele quer dizer. Leia junto com a parte 3 do GUIA.md.

Uso: python codigo/02_regressao_multipla.py
"""
import numpy as np
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor

from comum import br, carregar, leia, pct, titulo

# ---------------------------------------------------------------------------
titulo("Lição 3.1. Duas variáveis explicativas ao mesmo tempo (base GPA1)")
g = carregar("gpa1")
print(f"Alunos: {len(g)}. Médias: nota na faculdade (colGPA) {br(g.colGPA.mean(), 2)}, "
      f"nota no ensino médio (hsGPA) {br(g.hsGPA.mean(), 2)}, ACT {br(g.ACT.mean(), 1)}")
leia("colGPA e hsGPA são médias de notas numa escala de 0 a 4 (4 = só notas máximas). ACT é um")
leia("exame nacional de admissão nos EUA, parecido com o ENEM, com escala de 1 a 36.")

simples = smf.ols("colGPA ~ ACT", data=g).fit()
multipla = smf.ols("colGPA ~ hsGPA + ACT", data=g).fit()
print(f"\nSó com ACT:      colGPA = {br(simples.params['Intercept'], 3)} + {br(simples.params['ACT'], 4)} ACT"
      f"                     R² {br(simples.rsquared, 3)}")
print(f"Com hsGPA e ACT: colGPA = {br(multipla.params['Intercept'], 3)} + {br(multipla.params['hsGPA'], 3)} hsGPA"
      f" + {br(multipla.params['ACT'], 4)} ACT     R² {br(multipla.rsquared, 3)}")
bh, ba, bs = multipla.params["hsGPA"], multipla.params["ACT"], simples.params["ACT"]
leia(f"hsGPA: comparando dois alunos com o MESMO ACT, o que tem 1 ponto a mais de média no ensino médio")
leia(f"tem, em média, {br(bh, 2)} ponto a mais de média na faculdade. É um efeito grande numa escala de 0 a 4.")
leia(f"ACT: com a MESMA nota de ensino médio, 10 pontos a mais no ACT estão associados a só {br(10 * ba, 3)}")
leia(f"ponto a mais na faculdade. Praticamente nada.")
leia(f"Sozinho, o ACT parecia valer {br(bs, 4)} por ponto, {br(bs / ba, 1)} vezes mais. Por quê? Quem vai bem no ACT")
leia("também costuma ter boa nota no ensino médio. A regressão simples dava ao ACT o crédito que era do hsGPA.")
leia("Isso é o 'ceteris paribus' (tudo o mais constante): na regressão múltipla, cada coeficiente compara")
leia("pessoas iguais nas OUTRAS variáveis do modelo.")

# ---------------------------------------------------------------------------
titulo("Lição 3.2. O que 'manter constante' significa na conta: parcializar")
g["ACT_limpo"] = smf.ols("ACT ~ hsGPA", data=g).fit().resid
passo2 = smf.ols("colGPA ~ ACT_limpo", data=g).fit()
print("Passo 1: regredir ACT em hsGPA e guardar o resíduo (a parte do ACT que o hsGPA não prevê).")
print(f"Passo 2: regredir colGPA nesse resíduo -> inclinação = {br(passo2.params['ACT_limpo'], 4)}")
print(f"Coeficiente do ACT na regressão múltipla             = {br(ba, 4)}")
leia("São idênticos. O coeficiente de uma variável na regressão múltipla usa só a parte dela que NÃO")
leia("anda junto com as outras variáveis. Esse resultado tem nome: teorema de Frisch-Waugh-Lovell.")
leia("É por isso que dizemos que a regressão múltipla 'controla' pelas outras variáveis.")

# ---------------------------------------------------------------------------
titulo("Lição 3.3. Salário, educação, experiência e tempo de empresa (base WAGE1)")
w = carregar("wage1")
m = smf.ols("np.log(wage) ~ educ + exper + tenure", data=w).fit()
p = m.params
print(f"log(salário) = {br(p['Intercept'], 3)} + {br(p['educ'], 4)} educ + {br(p['exper'], 4)} exper"
      f" + {br(p['tenure'], 4)} tenure    n = {int(m.nobs)}, R² = {br(m.rsquared, 3)}")
leia(f"educ: com a mesma experiência e o mesmo tempo de empresa, 1 ano a mais de estudo está associado a um")
leia(f"salário cerca de {pct(p['educ'])} maior. Na regressão simples (Lição 2.6) eram 8,3%.")
leia(f"exper (anos de mercado de trabalho): 1 ano a mais, {pct(p['exper'], 2)} a mais de salário, com o resto igual.")
leia(f"tenure (anos no emprego atual): 1 ano a mais, {pct(p['tenure'])} a mais de salário, com o resto igual.")
ambos = p["exper"] + p["tenure"]
leia(f"Quem fica mais um ano na mesma empresa ganha 1 de exper E 1 de tenure ao mesmo tempo:")
leia(f"{br(p['exper'], 4)} + {br(p['tenure'], 4)} = {br(ambos, 4)}, ou seja, cerca de {pct(ambos)} a mais.")
leia(f"R² = {br(m.rsquared, 3)}: as três variáveis juntas explicam {pct(m.rsquared, 0)} da variação do log do salário.")

# ---------------------------------------------------------------------------
titulo("Lição 3.4. O R² nunca cai quando você adiciona uma variável")
rng = np.random.default_rng(3)
w["ruido"] = rng.normal(size=len(w))  # número sorteado, sem nenhuma relação com salário
m_r = smf.ols("np.log(wage) ~ educ + exper + tenure + ruido", data=w).fit()
print(f"R² sem a variável inventada: {br(m.rsquared, 5)}    R² ajustado: {br(m.rsquared_adj, 5)}")
print(f"R² com a variável inventada: {br(m_r.rsquared, 5)}    R² ajustado: {br(m_r.rsquared_adj, 5)}")
leia("Adicionamos um número sorteado ao acaso e mesmo assim o R² subiu um pouquinho. O MQO sempre")
leia("consegue usar qualquer variável nova para encaixar um pouco melhor os dados desta amostra.")
leia("Por isso, R² maior não prova que um modelo é melhor. O R² ajustado desconta o número de variáveis")
leia("e, aqui, caiu: sinal de que a variável nova não ajuda (o cap. 6 volta a esse ponto).")

# ---------------------------------------------------------------------------
titulo("Lição 3.5. Multicolinearidade: quando as variáveis explicativas andam juntas")
X = w[["educ", "exper", "tenure"]].assign(constante=1.0)
for i, nome in enumerate(["educ", "exper", "tenure"]):
    r2j = smf.ols(f"{nome} ~ " + " + ".join(v for v in ["educ", "exper", "tenure"] if v != nome), data=w).fit().rsquared
    fiv = variance_inflation_factor(X.values, i)
    print(f"{nome:>6}: R²_j = {br(r2j, 3)}   FIV = 1/(1 - R²_j) = {br(fiv, 2)}   erro-padrão = {br(m.bse[nome], 4)}")
leia("R²_j mede o quanto uma variável explicativa é prevista pelas OUTRAS. O FIV (fator de inflação da variância; VIF em inglês) diz quantas vezes a")
leia("variância do coeficiente aumenta por causa disso. Aqui todos os FIVs estão perto de 1 ou 2: as variáveis")
leia("são parecidas o bastante para haver alguma sobreposição, mas não o suficiente para atrapalhar.")
leia("Uma referência comum (e arbitrária) é se preocupar com FIV acima de 10.")
w["educ_meses"] = 12 * w.educ
posto = np.linalg.matrix_rank(w[["educ", "educ_meses", "exper"]].assign(c=1.0).values)
print(f"\nColocando educ e educ_meses (= 12 × educ) no mesmo modelo: 4 colunas, mas posto da matriz = {posto}")
leia("Se uma variável é combinação exata das outras (colinearidade PERFEITA), não existe 'manter as outras")
leia("constantes': mudar educ muda educ_meses junto. O MQO não consegue separar os efeitos e o modelo")
leia("precisa perder uma variável. É a violação da hipótese RLM.3 do livro.")

# ---------------------------------------------------------------------------
titulo("Lição 3.6. Quanto a reta erra e quanto o coeficiente pode variar")
sigma = np.sqrt(m.ssr / m.df_resid)
print(f"Graus de liberdade = n - k - 1 = {int(m.nobs)} - 3 - 1 = {int(m.df_resid)}")
print(f"sigma-chapéu = raiz(SQR / gl) = {br(sigma, 3)}")
leia(f"Em log, sigma = {br(sigma, 2)} quer dizer que o salário real costuma ficar, grosso modo, {br(100 * sigma, 0)}% acima ou")
leia("abaixo do previsto. Sobra muita variação: pessoas parecidas no papel ganham salários bem diferentes.")
for nome in ["educ", "exper", "tenure"]:
    c, e = p[nome], m.bse[nome]
    print(f"{nome:>6}: coeficiente {br(c, 4)}   erro-padrão {br(e, 4)}   coef ± 2 EP: [{br(c - 2 * e, 4)} ; {br(c + 2 * e, 4)}]")
leia(f"educ: o retorno estimado de {pct(p['educ'])} poderia ficar, com outra amostra, entre cerca de "
     f"{pct(p['educ'] - 2 * m.bse['educ'])} e {pct(p['educ'] + 2 * m.bse['educ'])}.")
leia("Nenhum dos três intervalos inclui zero. O capítulo 4 transforma essa regra prática em testes formais.")
