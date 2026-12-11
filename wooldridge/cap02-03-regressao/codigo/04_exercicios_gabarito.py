"""Gabarito dos exercícios da parte 6 do GUIA.md.

Tente resolver cada exercício sozinho antes de rodar este script. Cada resposta
imprime os números e, abaixo, a interpretação esperada.

Uso: python codigo/04_exercicios_gabarito.py
"""
import numpy as np
import statsmodels.formula.api as smf

from comum import br, carregar, leia, pct, titulo

# ---------------------------------------------------------------------------
titulo("Exercício 1. Plano de previdência 401(k): adesão e contrapartida da empresa (base 401K; exercício em computador C1 do cap. 2)")
d = carregar("401k")
print(f"(a) Planos: {len(d)}. Média de prate: {br(d.prate.mean(), 2)}%. Média de mrate: {br(d.mrate.mean(), 3)}")
leia(f"Em média, {br(d.prate.mean(), 1)}% dos funcionários aderem. A empresa deposita, em média, US$ {br(d.mrate.mean(), 2)}")
leia("para cada US$ 1 que o funcionário poupa no plano.")
m = smf.ols("prate ~ mrate", data=d).fit()
b0, b1 = m.params
print(f"(b) prate = {br(b0, 2)} + {br(b1, 2)} mrate     n = {int(m.nobs)}, R² = {br(m.rsquared, 3)}")
leia(f"Intercepto: num plano em que a empresa não coloca nada (mrate = 0), a adesão prevista é {br(b0, 1)}%.")
leia(f"Inclinação: cada US$ 1 a mais de contrapartida por US$ 1 poupado está associado a {br(b1, 1)} pontos")
leia(f"percentuais a mais de adesão. Aumentar mrate de 0,50 para 0,60 (+0,10) -> +{br(0.1 * b1, 2)} ponto percentual.")
prev = b0 + b1 * 3.5
print(f"(c) Previsão para mrate = 3,5: {br(prev, 1)}%")
leia(f"Uma adesão de {br(prev, 1)}% é impossível (máximo é 100%). A reta não sabe que existe um teto: ela foi")
leia("ajustada onde há muitos dados (mrate quase sempre abaixo de 1) e extrapolar longe disso dá absurdos.")
print(f"(d) R² = {br(m.rsquared, 3)}")
leia(f"A contrapartida explica só {pct(m.rsquared, 1)} da variação da adesão entre os planos. Muitas outras coisas importam.")

# ---------------------------------------------------------------------------
titulo("Exercício 2. Trabalho e sono (base SLEEP75; C3 do cap. 2)")
d = carregar("sleep75")
m = smf.ols("sleep ~ totwrk", data=d).fit()
b0, b1 = m.params
print(f"(a) sleep = {br(b0, 1)} + ({br(b1, 4)}) totwrk     n = {int(m.nobs)}, R² = {br(m.rsquared, 3)}")
leia("As duas variáveis estão em MINUTOS POR SEMANA.")
leia(f"Intercepto: quem não trabalha dorme, previsto, {br(b0, 0)} minutos por semana = {br(b0 / 60 / 7, 1)} horas por noite.")
leia(f"Inclinação: cada minuto a mais de trabalho está associado a {br(-b1, 2)} minuto a menos de sono.")
print(f"(b) Trabalhar 2 horas (120 min) a mais por semana: {br(120 * b1, 1)} minutos de sono por semana")
leia(f"Isso é cerca de {br(-120 * b1, 0)} minutos a menos por SEMANA, uns {br(-120 * b1 / 7, 1)} minutos por noite. Um efeito pequeno.")
leia("Trabalhar 1 hora a mais 'custa' uns 9 minutos de sono; o resto do tempo sai de outras atividades.")

# ---------------------------------------------------------------------------
titulo("Exercício 3. QI e salário (base WAGE2; C4 do cap. 2)")
d = carregar("wage2")
print(f"(a) Salário mensal médio: US$ {br(d.wage.mean(), 2)}. QI médio: {br(d.IQ.mean(), 2)}, desvio-padrão {br(d.IQ.std(), 2)}")
m = smf.ols("wage ~ IQ", data=d).fit()
print(f"(b) wage = {br(m.params['Intercept'], 2)} + {br(m.params['IQ'], 3)} IQ     R² = {br(m.rsquared, 3)}")
leia(f"15 pontos de QI a mais (1 desvio-padrão) -> salário mensal US$ {br(15 * m.params['IQ'], 2)} maior, em média.")
leia(f"R² = {br(m.rsquared, 3)}: o QI explica menos de 10% da variação dos salários.")
ml = smf.ols("np.log(wage) ~ IQ", data=d).fit()
print(f"(c) log(wage) = {br(ml.params['Intercept'], 3)} + {br(ml.params['IQ'], 4)} IQ")
leia(f"Cada ponto de QI -> salário {pct(ml.params['IQ'], 2)} maior. 15 pontos -> cerca de {pct(15 * ml.params['IQ'], 1)} maior.")

# ---------------------------------------------------------------------------
titulo("Exercício 4. Cigarro na gravidez e peso ao nascer (base BWGHT; C1 do cap. 3)")
d = carregar("bwght")
curta = smf.ols("bwght ~ cigs", data=d).fit()
longa = smf.ols("bwght ~ cigs + faminc", data=d).fit()
print(f"(a) Curta: bwght = {br(curta.params['Intercept'], 2)} + ({br(curta.params['cigs'], 4)}) cigs")
print(f"    Longa: bwght = {br(longa.params['Intercept'], 2)} + ({br(longa.params['cigs'], 4)}) cigs + {br(longa.params['faminc'], 4)} faminc")
leia("bwght está em onças (1 onça ≈ 28,35 g); cigs é cigarros por dia na gravidez; faminc é renda familiar em mil dólares.")
c = longa.params["cigs"]
leia(f"Com a mesma renda, cada cigarro por dia está associado a {br(-c, 2)} onça ({br(-c * 28.35, 1)} g) a menos ao nascer.")
leia(f"Um maço por dia (20 cigarros): {br(-20 * c, 1)} onças ≈ {br(-20 * c * 28.35, 0)} g a menos.")
r = d[["cigs", "faminc"]].corr().iloc[0, 1]
print(f"(b) Correlação entre cigs e faminc: {br(r, 3)}")
leia("Famílias mais ricas fumam menos (correlação negativa) e renda maior anda com bebês mais pesados (coef. positivo).")
leia("Positivo × negativo = viés NEGATIVO ao omitir a renda: a regressão curta exagera o efeito do cigarro.")
leia(f"De fato: {br(curta.params['cigs'], 3)} (curta) é mais negativo que {br(c, 3)} (longa). Mas a diferença é pequena.")
print(f"(c) R² curta {br(curta.rsquared, 3)}, R² longa {br(longa.rsquared, 3)}")
leia("Os dois R² são baixíssimos: o peso ao nascer depende de muita coisa que não está no modelo.")
leia("Isso não invalida a estimativa do efeito do cigarro (o que importa para isso é a hipótese RLM.4).")

# ---------------------------------------------------------------------------
titulo("Exercício 5. Preço de casas (base HPRICE1; C2 do cap. 3)")
d = carregar("hprice1")
m = smf.ols("price ~ sqrft + bdrms", data=d).fit()
p = m.params
print(f"(a) price = {br(p['Intercept'], 2)} + {br(p['sqrft'], 4)} sqrft + {br(p['bdrms'], 2)} bdrms     n = {int(m.nobs)}, R² = {br(m.rsquared, 3)}")
leia("price está em MIL dólares; sqrft é a área em pés quadrados (1 pé² ≈ 0,093 m²); bdrms é o número de quartos.")
print(f"(b) Um quarto a mais, mesma área: +{br(p['bdrms'], 2)} mil dólares")
leia(f"Transformar uma sala em quarto, sem mudar a área, está associado a US$ {br(1000 * p['bdrms'], 0)} a mais no preço.")
extra = p["bdrms"] + 140 * p["sqrft"]
print(f"(c) Um quarto novo de 140 pés²: {br(p['bdrms'], 2)} + 140 × {br(p['sqrft'], 4)} = {br(extra, 2)} mil dólares")
leia("Agora a casa ganha um quarto E área, então somamos os dois efeitos: o valor mais que dobra.")
print(f"(d) R² = {br(m.rsquared, 3)}")
leia(f"Área e quartos explicam {pct(m.rsquared, 0)} da variação dos preços.")
prev = m.fittedvalues.iloc[0]
print(f"(e) Primeira casa: preço {br(d.price.iloc[0], 1)}, previsto {br(prev, 2)}, resíduo {br(d.price.iloc[0] - prev, 2)}")
leia(f"O comprador pagou US$ {br(1000 * (prev - d.price.iloc[0]), 0)} a menos do que o modelo prevê: pela régua do modelo, pagou barato.")
leia("Mas o resíduo também inclui tudo que o modelo ignora (localização, estado de conservação...).")

# ---------------------------------------------------------------------------
titulo("Exercício 6. Parcializar à mão (base WAGE1; extra, sobre a seção 3.2)")
d = carregar("wage1")
d["lwage"] = np.log(d.wage)
d["r_educ"] = smf.ols("educ ~ exper + tenure", data=d).fit().resid
passo = smf.ols("lwage ~ r_educ", data=d).fit().params["r_educ"]
mult = smf.ols("lwage ~ educ + exper + tenure", data=d).fit().params["educ"]
print(f"Coef. de educ na regressão múltipla: {br(mult, 6)}   inclinação em r_educ: {br(passo, 6)}")
leia("Iguais: o coeficiente da múltipla é o efeito da parte de educ que exper e tenure não explicam.")

# ---------------------------------------------------------------------------
titulo("Exercício 7. Unidades (base CEOSAL1; extra, sobre a seção 2.4)")
d = carregar("ceosal1")
m = smf.ols("salary ~ roe", data=d).fit()
d["salario_dolares"] = 1000 * d.salary
d["roe_decimal"] = d.roe / 100
m2 = smf.ols("salario_dolares ~ roe_decimal", data=d).fit()
print(f"(a) salary (mil US$) = {br(m.params['Intercept'], 2)} + {br(m.params['roe'], 3)} roe (%)")
leia(f"Rentabilidade (retorno sobre o patrimônio) 1 ponto percentual maior -> salário US$ {br(1000 * m.params['roe'], 0)} maior por ano.")
print(f"(b) salário (US$) = {br(m2.params['Intercept'], 0)} + {br(m2.params['roe_decimal'], 0)} roe (decimal)")
leia("Salário ×1000 multiplica os dois coeficientes por 1000. roe ÷100 multiplica a inclinação por 100.")
leia(f"No total, a inclinação fica 100.000 vezes maior. Leitura: roe passar de 0 para 1 (de 0% para 100%) somaria")
leia(f"US$ {br(m2.params['roe_decimal'], 0)}; 0,01 a mais (1 ponto percentual) soma US$ {br(m2.params['roe_decimal'] / 100, 0)}, o mesmo de (a).")
print(f"(c) R² nos dois casos: {br(m.rsquared, 4)} e {br(m2.rsquared, 4)}")
leia(f"Iguais. E baixíssimo: a rentabilidade explica só {pct(m.rsquared, 1)} da variação do salário dos presidentes.")
