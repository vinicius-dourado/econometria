# Guia de estudo: inferência na regressão múltipla (Wooldridge, capítulo 4)

Este é o terceiro passo da trilha do laboratório, depois dos [capítulos 2 e 3](../cap02-03-regressao/GUIA.md) (regressão simples e múltipla). Ele cobre o capítulo 4 de *Introdução à Econometria: Uma Abordagem Moderna*, de Jeffrey Wooldridge (7ª edição, tradução da Cengage), e usa as bases de dados do próprio livro. Todo termo é explicado na primeira vez que aparece e todo número vem com o que ele quer dizer.

**A pergunta do capítulo.** Nos capítulos 2 e 3 aprendemos a calcular coeficientes. Mas eles vêm de **uma** amostra: com outra amostra, sairiam outros números. Então, quando a regressão diz que um ano de experiência vale 0,41% de salário, como saber se isso não é só sorte da amostra? O capítulo 4 dá as ferramentas para responder: o **teste t**, o **intervalo de confiança** e o **teste F**.

**Como usar.** Leia o capítulo do livro e este guia lado a lado. Rode os scripts e confira:

```bash
pip install -r requirements.txt   # na raiz do repositório
cd wooldridge/cap04-inferencia
python codigo/01_teste_t.py               # seções 4.1 e 4.2
python codigo/02_intervalo_confianca.py   # seções 4.3 e 4.4
python codigo/03_teste_f.py               # seções 4.5 e 4.6
python codigo/04_exercicios_gabarito.py   # gabarito (rode depois de tentar!)
```

Nos scripts, cada resultado vem seguido de linhas que começam com `->`, que dizem o que o número significa. A saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt). Quando um resultado é um exemplo do livro, o guia diz qual. Os números devem bater com o livro, a menos de arredondamento (o livro arredonda os coeficientes antes de dividir, por isso às vezes o t dele difere do nosso na segunda casa).

## Sumário

1. [Antes de começar: vocabulário dos testes](#1-antes-de-começar-vocabulário-dos-testes)
2. [O teste t (seções 4.1 e 4.2)](#2-o-teste-t-seções-41-e-42)
3. [Significância estatística e significância econômica](#3-significância-estatística-e-significância-econômica)
4. [Intervalos de confiança e combinações de parâmetros (seções 4.3 e 4.4)](#4-intervalos-de-confiança-e-combinações-de-parâmetros-seções-43-e-44)
5. [O teste F (seções 4.5 e 4.6)](#5-o-teste-f-seções-45-e-46)
6. [As hipóteses, em uma página](#6-as-hipóteses-em-uma-página)
7. [Receita: qual teste usar](#7-receita-qual-teste-usar)
8. [Exercícios](#8-exercícios)
9. [Onde isso aparece no artigo de Botelho, Madeira e Rangel](#9-onde-isso-aparece-no-artigo-de-botelho-madeira-e-rangel)
10. [Glossário](#10-glossário)
11. [Mapa: guia × livro](#11-mapa-guia--livro)

---

## 1. Antes de começar: vocabulário dos testes

Um teste de hipóteses funciona como um julgamento. O réu é "inocente até prova em contrário"; só condenamos se as provas forem fortes.

**Hipótese nula (H0).** A afirmação que fica de pé até prova em contrário. Quase sempre é "esta variável não tem efeito": H0: β = 0.

**Hipótese alternativa (H1).** O que aceitamos se a prova contra H0 for forte. Pode ser **bilateral** (β ≠ 0: tem efeito, para qualquer lado) ou **unilateral** (β > 0, ou β < 0: tem efeito, e para um lado específico).

**Rejeitar ou não rejeitar.** Só há esses dois resultados. "Não rejeitar H0" **não** prova que H0 é verdadeira, assim como "absolvido por falta de provas" não prova inocência. Por isso o livro evita dizer "aceitamos H0".

**Nível de significância (α).** O risco que aceitamos de rejeitar H0 quando ela é verdadeira (condenar um inocente). Os mais usados são 5% (α = 0,05), 10% e 1%.

**Valor crítico.** A linha de corte. Se a estatística do teste passa dela, rejeitamos H0.

**p-valor.** A probabilidade de obter um resultado tão extremo quanto o nosso **se H0 fosse verdadeira**. p pequeno quer dizer "isso seria muito raro se não houvesse efeito". Regra: rejeitamos H0 ao nível α quando p < α.

**Estatisticamente significante.** Jargão para "rejeitamos H0: β = 0". "Significante a 5%" quer dizer que rejeitamos com α = 0,05.

**Graus de liberdade (gl).** n − k − 1: observações menos parâmetros estimados (k variáveis mais o intercepto). Eles definem qual curva t ou F usar.

---

## 2. O teste t (seções 4.1 e 4.2)

### A ideia

A estatística t responde: **a quantos erros-padrão a estimativa está do valor da hipótese?**

$$t = \frac{\hat\beta_j - a_j}{\text{ep}(\hat\beta_j)}$$

onde aⱼ é o valor que H0 afirma (quase sempre 0). Se H0 for verdadeira, estimativas a mais de uns 2 erros-padrão de aⱼ são raras. Quando H0 é β = 0, a fórmula vira t = β̂ / ep(β̂), e é esse o número que todo programa imprime ao lado do coeficiente.

### Lição 4.1: por que a estatística t segue uma curva conhecida (simulação)

O script cria uma população em que sabemos a verdade (β₁ = 0,5), tira 10.000 amostras de 30 pessoas e calcula, em cada uma, t = (β̂₁ − 0,5) / ep(β̂₁).

```
Média das 10.000 estatísticas t: -0,012   desvio-padrão: 1,045
Valor crítico de 5% bicaudal da t com 28 gl: 2,048
Fração das amostras com |t| > 2,048: 5,35%
```

| Número | O que quer dizer |
|---|---|
| −0,012 | Em média, o t fica em zero: a estimativa não erra sistematicamente (o MQO é não viesado) |
| 1,045 | O t costuma se afastar uns 1,0 de zero: é por isso que medimos em "erros-padrão" |
| 28 | Graus de liberdade: 30 observações − 2 parâmetros (intercepto e inclinação) |
| 2,048 | Valor crítico: na curva t com 28 gl, só 5% dos casos ficam além de ±2,048 |
| **5,35%** | Na simulação, 5,35% das amostras deram |t| > 2,048, quase exatamente os 5% previstos |

![Distribuição t](resultados/fig1_distribuicao_t.png)

O histograma (as estatísticas simuladas) cai em cima da curva teórica. Isso é o **Teorema 4.1** do livro: sob as hipóteses RLM.1 a RLM.6, (β̂ⱼ − βⱼ)/ep(β̂ⱼ) tem distribuição **t de Student com n − k − 1 graus de liberdade**. A t parece a normal, com as caudas um pouco mais grossas; com mais de uns 120 gl, as duas são praticamente iguais.

A hipótese nova aqui é a **RLM.6 (normalidade)**: o erro u tem distribuição normal. Ela garante que a curva seja *exatamente* a t. Sem ela, a t continua valendo de forma aproximada em amostras grandes (é o assunto do capítulo 5).

### Lição 4.2: teste unilateral (Exemplo 4.1, base WAGE1)

O modelo é o mesmo da Lição 3.3 do guia anterior: log(salário) em educação, experiência e tempo de empresa.

```
  educ: coeficiente 0,0920   erro-padrão 0,0073   t = 12,56
 exper: coeficiente 0,0041   erro-padrão 0,0017   t = 2,39
tenure: coeficiente 0,0221   erro-padrão 0,0031   t = 7,13
n = 526, graus de liberdade = 522
Valores críticos unilaterais: 5% -> 1,648   1% -> 2,334
```

Pergunta: a experiência aumenta o salário, mantendo educação e tempo de empresa fixos? H0: β_exper = 0 contra H1: β_exper > 0.

| Número | O que quer dizer |
|---|---|
| 0,0041 | 1 ano a mais de experiência → salário **0,41%** maior, com educ e tenure iguais |
| 0,0017 | Erro-padrão: com outra amostra, o 0,0041 poderia mudar uns 0,0017 |
| **2,39** | t = 0,0041 / 0,0017: a estimativa está 2,39 erros-padrão acima de zero (o livro, com números arredondados, chega a 2,41) |
| 522 | gl = 526 − 3 − 1 |
| 1,648 | Valor crítico unilateral de 5%: rejeitamos H0 se t > 1,648 |
| 2,334 | Valor crítico unilateral de 1% |

**Conclusão.** 2,39 > 2,334: rejeitamos H0 até a 1%. A experiência é "estatisticamente maior que zero". Mas repare no tamanho: 10 anos de experiência valem cerca de 4% de salário, menos do que meio ano de estudo (0,092 por ano). Significante não quer dizer grande (seção 3).

**Por que "unilateral"?** Só olhamos uma ponta da curva: um t muito negativo não serviria como prova de H1: β > 0. Todo o risco de 5% fica na ponta da direita, e o crítico (1,648) é menor que o do teste bilateral (1,96).

### Lição 4.3: teste bilateral e p-valor (Exemplo 4.3, base GPA1)

Nota na faculdade (colGPA, de 0 a 4) em nota do ensino médio (hsGPA), ACT (exame de admissão, de 1 a 36) e `skipped` (aulas perdidas por semana).

```
n = 141, graus de liberdade = 137. Valores críticos bilaterais: 5% -> 1,977   1% -> 2,612
   hsGPA: coef 0,4118   EP 0,0937   t = 4,40   p-valor = < 0,0001
     ACT: coef 0,0147   EP 0,0106   t = 1,39   p-valor = 0,1658
 skipped: coef -0,0831   EP 0,0260   t = -3,20   p-valor = 0,0017
R² = 0,234
```

Teste bilateral: H0: β = 0 contra H1: β ≠ 0. Rejeitamos se **|t|** (o t sem o sinal) passar do crítico.

| Número | O que quer dizer |
|---|---|
| 1,977 | Crítico bilateral de 5% com 137 gl. Maior que o unilateral (1,656), porque os 5% se dividem em 2,5% em cada ponta |
| 4,40 (hsGPA) | Muito acima de 2,612: significante a 1%. 1 ponto a mais no ensino médio → 0,41 ponto a mais na faculdade |
| **1,39 (ACT)** | Abaixo de 1,977: **não rejeitamos** H0. Com hsGPA e faltas iguais, o ACT não tem efeito distinguível de zero |
| 0,1658 (p do ACT) | Se o ACT não tivesse efeito nenhum, um |t| de 1,39 ou maior apareceria em 17% das amostras. Nada raro: não há prova contra H0 |
| −3,20 (skipped) | |t| > 2,612: significante a 1%. Cada aula perdida por semana → nota 0,083 menor. Faltar a 5 aulas por semana custa uns 0,42 ponto |
| 0,0017 (p do skipped) | Um resultado assim aconteceria em 0,17% das amostras se faltar não importasse. Muito raro: rejeitamos H0 |
| 0,234 | As três variáveis explicam 23% da variação das notas na faculdade |

**Como ler um p-valor.** Ele é o menor nível de significância em que rejeitaríamos H0. p = 0,0017 → rejeita a 1% (0,0017 < 0,01). p = 0,1658 → não rejeita nem a 10%. O p-valor **não** é "a probabilidade de H0 ser verdadeira".

### Lição 4.4: unilateral para o outro lado (Exemplo 4.2, base MEAP93)

Escolas de ensino médio de Michigan. `math10` = % de alunos aprovados num exame padronizado de matemática; `totcomp` = remuneração anual média dos professores (salário + benefícios, em US$); `staff` = funcionários por mil alunos; `enroll` = número de matrículas. Pergunta: escolas maiores vão pior? H0: β_enroll = 0 contra H1: β_enroll < 0.

```
n = 408, gl = 404. Valor crítico unilateral de 5% (lado esquerdo): -1,649
Modelo em nível: enroll coef -0,00020   EP 0,00022   t = -0,92   R² 0,0541
Modelo em log:   log(enroll) coef -1,268   EP 0,693   t = -1,83   R² 0,0654
p-valor unilateral do modelo em log: 0,034
```

| Número | O que quer dizer |
|---|---|
| −1,649 | Com H1: β < 0, a região de rejeição fica na ponta **esquerda**: rejeitamos se t < −1,649 |
| −0,00020 | Modelo em nível: 100 alunos a mais → taxa de aprovação 0,02 ponto percentual menor. Minúsculo |
| −0,92 | Não passa de −1,649: não rejeitamos H0 no modelo em nível |
| −1,268 | Modelo nível-log (tudo em log, menos o y): matrícula 10% maior → aprovação **0,13 ponto percentual** menor (−1,268 ÷ 10) |
| −1,83 | Passa de −1,649: rejeitamos H0 a 5% no modelo em log |
| 0,034 | p-valor unilateral: rejeita a 5%, não a 1% |

**Moral.** A conclusão mudou com a forma funcional. O livro prefere o modelo em log porque o R² é um pouco maior e porque o efeito de mais 100 alunos deve ser diferente numa escola de 500 e numa de 5.000. Mesmo assim, o efeito é pequeno: escolas maiores são, no máximo, um pouco piores.

### Lição 4.5: testar β igual a outro número (Exemplos 4.4 e 4.5)

Nem sempre a pergunta é "β = 0?". A fórmula geral é t = (β̂ − a) / ep(β̂).

**Exemplo 4.4 (base CAMPUS).** Crimes por ano no campus em função do número de alunos da universidade, em log-log:

```
CAMPUS: log(crime) = -6,63 + 1,270 log(enroll)   n = 97, R² 0,585
EP = 0,110.  t para H0: beta = 1  ->  (1,270 - 1) / 0,110 = 2,46
Valor crítico unilateral 5% (95 gl): 1,661   p-valor unilateral: 0,0079
```

| Número | O que quer dizer |
|---|---|
| 1,270 | Elasticidade: universidade 1% maior → 1,27% mais crimes |
| 0,110 | Erro-padrão da elasticidade |
| **2,46** | Testa H0: β = 1 ("o crime cresce na mesma proporção que a universidade") contra H1: β > 1 ("cresce mais que proporcionalmente"). O t impresso pelo programa (11,57) testa β = 0, uma pergunta sem graça: é óbvio que mais alunos trazem mais crimes |
| 0,0079 | Rejeitamos H0 a 1%: há indício de que o crime cresce mais rápido que o tamanho da universidade |

Cuidado: o modelo não tem controles (policiamento, localização). É uma regressão simples.

**Exemplo 4.5 (base HPRICE2).** Preço mediano das casas em bairros de Boston em função da poluição do ar (`nox`), distância aos centros de emprego (`dist`), número médio de cômodos (`rooms`) e alunos por professor nas escolas (`stratio`).

```
HPRICE2: coeficiente de log(nox) = -0,954, EP = 0,117, n = 506, R² 0,584
t para H0: beta = -1  ->  (-0,954 - (-1)) / 0,117 = 0,398   p-valor bilateral: 0,691
```

| Número | O que quer dizer |
|---|---|
| −0,954 | Elasticidade preço-poluição: 1% mais poluição → casas 0,95% mais baratas, com o resto constante |
| 0,398 | H0: β = −1 (valor sugerido por outro estudo). O t é minúsculo |
| 0,691 | Não rejeitamos H0: os dados são compatíveis com elasticidade −1 |

---

## 3. Significância estatística e significância econômica

**Significância estatística** é sobre o t: dá para distinguir o efeito de zero? **Significância econômica** (ou prática) é sobre o tamanho do coeficiente: o efeito importa no mundo real? São perguntas diferentes, e as duas precisam ser respondidas.

### Lição 4.6: dois casos opostos (Exemplos 4.6 e 4.7)

**Exemplo 4.6 (base 401K): significante, mas pequeno.** `prate` = % dos funcionários que aderem ao plano de previdência da empresa; `mrate` = contrapartida da empresa por dólar poupado; `age` = idade do plano; `totemp` = número de funcionários.

```
401K (n = 1534): totemp coef -0,00013   EP 0,000037   t = -3,52   p = 0,0004
                mrate  coef 5,442     EP 0,524     t = 10,38
```

| Número | O que quer dizer |
|---|---|
| −3,52 | totemp é significante até a 1% |
| −0,00013 | Mas 10.000 funcionários a mais → adesão só 1,3 ponto percentual menor. A empresa precisa crescer muito para o efeito aparecer |
| 5,442 | Para comparar: cada 1 de contrapartida (o dólar da empresa por dólar do funcionário) → 5,4 pontos de adesão |

Com n grande, o erro-padrão fica pequeno e até efeitos minúsculos ficam "significantes".

**Exemplo 4.7 (base JTRAIN): grande, mas não significante.** Empresas industriais de Michigan em 1987, só as sem sindicato. `scrap` = taxa de refugo (peças defeituosas a cada 100); `hrsemp` = horas de treinamento por funcionário; com controles de vendas e número de empregados (em log).

```
JTRAIN 1987, empresas sem sindicato (n = 29): hrsemp coef -0,0293   EP 0,0228   t = -1,28   p bilateral = 0,211   p unilateral = 0,106
```

| Número | O que quer dizer |
|---|---|
| −0,0293 | 1 hora a mais de treinamento → refugo 2,9% menor; 10 horas → **29% menor**. Efeito econômico grande |
| 29 | Só 29 empresas: pouca informação |
| −1,28 | Contra H1: β < 0, o crítico de 10% com 25 gl é −1,32. Não rejeitamos nem a 10% |
| 0,106 | p unilateral: perto de 10%. Há algum sinal, mas fraco |

**O que fazer com isso.** Num caso como o do 401K, diga "significante, mas pequeno". Num caso como o do JTRAIN, diga "o efeito estimado é grande, mas impreciso; com mais dados poderia ficar claro". Nunca diga só "significante" ou "não significante" sem mostrar o tamanho.

---

## 4. Intervalos de confiança e combinações de parâmetros (seções 4.3 e 4.4)

### Lição 4.7: o intervalo de confiança de 95% (Exemplo 4.8, base RDCHEM)

Um **intervalo de confiança (IC)** dá uma faixa de valores plausíveis para β, em vez de um número só:

$$\hat\beta_j \pm c \cdot \text{ep}(\hat\beta_j)$$

onde c é o valor crítico bilateral (≈ 1,96 com muitos gl, ≈ 2,05 com 29 gl). É a "regra das 2 vezes o erro-padrão" do guia anterior, agora exata.

Empresas químicas: gasto em pesquisa e desenvolvimento (`rd`, P&D) em função das vendas (`sales`) e da margem de lucro (`profmarg`, lucro como % das vendas).

```
n = 32 empresas químicas, gl = 29, valor crítico t(97,5%) = 2,045
log(sales): coef 1,0842   EP 0,0602   IC 95% = 1,0842 ± 2,045 × 0,0602 = [0,9611 ; 1,2073]
  profmarg: coef 0,0217   EP 0,0128   IC 95% = 0,0217 ± 2,045 × 0,0128 = [-0,0045 ; 0,0478]
```

| Número | O que quer dizer |
|---|---|
| 1,084 | Elasticidade: vendas 1% maiores → P&D 1,08% maior |
| [0,961 ; 1,207] | Faixa plausível para a elasticidade. **Não contém 0**: rejeitamos β = 0 a 5%. **Contém 1**: não rejeitamos que o P&D cresça na mesma proporção que as vendas |
| 0,0217 | 1 ponto percentual a mais de margem de lucro → P&D 2,2% maior |
| [−0,0045 ; 0,0478] | Contém 0: a margem de lucro não é significante a 5% (bilateral) |

**Regra que liga IC e teste.** Se o valor de H0 está **fora** do IC de 95%, rejeitamos H0 a 5% no teste bilateral. Se está **dentro**, não rejeitamos. Um IC responde de uma vez a todas as hipóteses do tipo "β = a".

### Lição 4.8: o que "95% de confiança" quer dizer

```
Valor verdadeiro: beta1 = 0,5. Intervalos de 95% que contêm o valor verdadeiro: 96 de 100
```

![Cobertura dos intervalos](resultados/fig2_cobertura_intervalos.png)

Cada linha horizontal é o IC de uma amostra diferente da mesma população. 96 contêm o valor verdadeiro (azul) e 4 não contêm (vermelho). Se repetíssemos com milhares de amostras, a fração se aproximaria de 95%.

| Frase | Certa ou errada? |
|---|---|
| "Se repetíssemos o estudo muitas vezes, 95% dos intervalos conteriam o β verdadeiro" | **Certa** |
| "Há 95% de probabilidade de β estar em [0,961 ; 1,207]" | Errada. β é um número fixo: ou está nesse intervalo, ou não está. A confiança é no **método** |

### Lição 4.9: testar uma combinação de parâmetros (seção 4.4, base TWOYEAR)

Às vezes a pergunta envolve dois coeficientes. Trabalhadores americanos: `jc` = anos em faculdade de 2 anos (*junior college*, cursos curtos), `univ` = anos em universidade de 4 anos, `exper` = meses de experiência.

```
log(salário) = 1,472 + 0,0667 jc + 0,0769 univ + 0,0049 exper   n = 6763, R² = 0,222
Erros-padrão: jc 0,0068   univ 0,0023   exper 0,00016
```

Pergunta: um ano de faculdade de 2 anos vale **menos** que um ano de universidade? H0: β_jc = β_univ contra H1: β_jc < β_univ. Chamando θ = β_jc − β_univ, a hipótese vira H0: θ = 0 contra H1: θ < 0.

O problema: o t de θ precisa do erro-padrão de β̂_jc − β̂_univ, e ele **não** é a soma dos dois erros-padrão. A fórmula usa a covariância entre as estimativas:

$$\text{ep}(\hat\beta_{jc} - \hat\beta_{univ}) = \sqrt{\text{Var}(\hat\beta_{jc}) + \text{Var}(\hat\beta_{univ}) - 2\,\text{Cov}(\hat\beta_{jc}, \hat\beta_{univ})}$$

```
Caminho 1, fórmula: theta = b_jc - b_univ = -0,0102
EP(theta) = raiz[Var(b_jc) + Var(b_univ) - 2 Cov(b_jc, b_univ)] = 0,0069
t = -0,0102 / 0,0069 = -1,47   p-valor unilateral = 0,0711

Caminho 2, reparametrizar: lwage ~ jc + totcoll + exper, com totcoll = jc + univ
Coeficiente de jc = -0,0102   EP = 0,0069   t = -1,47
```

**O truque da reparametrização.** Troque `univ` por `totcoll` = jc + univ (anos totais de ensino superior). No modelo novo, o coeficiente de jc passa a ser exatamente θ, e o programa já imprime o erro-padrão certo. Os dois caminhos dão o mesmo número.

| Número | O que quer dizer |
|---|---|
| −0,0102 | Um ano de jc vale cerca de 1 ponto percentual de salário a menos que um ano de universidade (6,7% contra 7,7%) |
| 0,0069 | Erro-padrão da diferença |
| −1,47 | Não passa do crítico de 5% (−1,645), mas passa do de 10% (−1,282) |
| 0,071 | p unilateral: rejeitamos H0 a 10%, não a 5% |

**Conclusão.** Há algum indício de que a faculdade de 2 anos rende um pouco menos por ano, mas a diferença é pequena. Em termos econômicos, os dois tipos de ensino rendem quase o mesmo.

---

## 5. O teste F (seções 4.5 e 4.6)

### A ideia

O teste t olha **um** coeficiente. O teste F testa **várias restrições ao mesmo tempo**, por exemplo "estas três variáveis, juntas, não importam". A lógica é comparar dois modelos:

- **Modelo irrestrito**: com todas as variáveis.
- **Modelo restrito**: impondo H0 (por exemplo, tirando as variáveis que H0 diz que não importam).

Tirar variáveis sempre piora o ajuste (a SQR, a soma dos resíduos ao quadrado, sobe). O F pergunta se ela sobe **demais** para ser acaso:

$$F = \frac{(\text{SQR}_r - \text{SQR}_{ir})/q}{\text{SQR}_{ir}/(n-k-1)} = \frac{(R^2_{ir} - R^2_r)/q}{(1-R^2_{ir})/(n-k-1)}$$

onde q é o número de restrições e n − k − 1 são os gl do modelo irrestrito. Se H0 for verdadeira, F segue a **distribuição F** com (q, n − k − 1) graus de liberdade. Rejeitamos H0 se F for maior que o valor crítico. O F nunca é negativo, então a região de rejeição fica só na ponta direita.

### Lição 4.10: três variáveis "insignificantes" que juntas importam (base MLB1)

Salários de jogadores da liga principal de beisebol dos EUA em 1993. `years` = anos na liga; `gamesyr` = jogos por ano; e três medidas de desempenho: `bavg` (média de rebatidas), `hrunsyr` (*home runs* por ano) e `rbisyr` (corridas impulsionadas por ano).

```
Modelo irrestrito (n = 353):
     years: coef 0,06886   EP 0,01211   t = 5,68
   gamesyr: coef 0,01255   EP 0,00265   t = 4,74
      bavg: coef 0,00098   EP 0,00110   t = 0,89
   hrunsyr: coef 0,01443   EP 0,01606   t = 0,90
    rbisyr: coef 0,01077   EP 0,00717   t = 1,50
```

Nenhuma das três medidas de desempenho tem |t| > 1,97. Olhando só os t, concluiríamos que o desempenho não afeta o salário. Absurdo. O teste F:

```
SQR restrito (sem as 3)  = 198,311   R² = 0,5971
SQR irrestrito (com as 3) = 183,186   R² = 0,6278
F = [(198,31 - 183,19) / 3] / [183,19 / 347] = 9,55
Forma R²: F = 9,55
Valores críticos F(3, 347): 5% -> 2,63   1% -> 3,84   p-valor = < 0,0001
```

| Número | O que quer dizer |
|---|---|
| 198,3 e 183,2 | Erro total que sobra sem e com as três variáveis. Tirá-las aumenta o erro em 15,1 |
| q = 3 | Três restrições: β_bavg = 0, β_hrunsyr = 0, β_rbisyr = 0 |
| 347 | gl do irrestrito: 353 − 5 − 1 |
| **9,55** | O aumento do erro, por restrição, em relação ao erro médio do irrestrito. Muito acima de 3,84 |
| < 0,0001 | Rejeitamos H0 até a 1%: o desempenho importa, sim |
| 0,891 | Correlação entre hrunsyr e rbisyr (impressa pelo script) |

![Teste F](resultados/fig3_teste_f_mlb1.png)

**Por que os t enganaram?** hrunsyr e rbisyr andam juntas (correlação de 0,89): quem faz *home runs* também impulsiona corridas. É a **multicolinearidade** da Lição 3.5 do guia anterior. O modelo percebe que o conjunto importa, mas não consegue separar o crédito de cada uma, e os erros-padrão individuais ficam grandes. O F não tem esse problema, porque pergunta sobre o conjunto.

### Lição 4.11: os dois modelos precisam usar as mesmas observações (Exemplo 4.9, base BWGHT)

Peso ao nascer (`bwght`, em onças) em cigarros por dia na gravidez (`cigs`), ordem de nascimento (`parity`), renda familiar (`faminc`) e anos de estudo da mãe e do pai (`motheduc`, `fatheduc`). H0: a educação dos pais não importa (β_motheduc = β_fatheduc = 0).

```
Base completa: 1388 bebês. Com educação do pai e da mãe preenchidas: 1191
Irrestrito (com motheduc, fatheduc): n = 1191, R² = 0,0387
Restrito na base toda:              n = 1388, R² = 0,0348  <- ERRADO comparar
Restrito na mesma amostra:          n = 1191, R² = 0,0364
F = 1,437   crítico 5% F(2, 1185) = 3,00   p-valor = 0,238
```

| Número | O que quer dizer |
|---|---|
| 1191 | Faltam dados de educação para 197 bebês. O programa descarta essas linhas no modelo irrestrito |
| 0,0348 | Se rodarmos o restrito na base toda, ele usa 1.388 bebês. Os R² viriam de amostras diferentes e o F seria inválido |
| 0,0364 | O restrito certo, nas mesmas 1.191 linhas |
| **1,44** | Abaixo de 3,00: não rejeitamos H0 |
| 0,238 | Com cigarros, ordem e renda constantes, a educação dos pais, em conjunto, não tem efeito distinguível de zero |

### Lição 4.12: o F de significância geral

```
MLB1, modelo com 5 variáveis: F = 117,06   p-valor = < 0,0001
BWGHT, modelo com 5 variáveis: F = 9,55   p-valor = < 0,0001   R² = 0,0387
```

Todo programa imprime um F "da regressão". Ele testa H0: **todos** os coeficientes, menos o intercepto, são zero (nenhuma variável explica y). O modelo restrito tem só o intercepto, com R² = 0.

| Número | O que quer dizer |
|---|---|
| 117,06 | No beisebol, as cinco variáveis juntas explicam o salário, com folga |
| 9,55 e R² 0,039 | No peso ao nascer, o modelo explica só 3,9% da variação, mas o F rejeita H0. Explica pouco, mas explica algo: R² baixo e F significante convivem bem |

### Lição 4.13: o t é um caso particular do F

```
MLB1: t de bavg = 0,8868   t² = 0,7864   F de 'bavg = 0' = 0,7864
```

Com **uma** restrição, F = t², e os p-valores bilaterais são iguais. Para hipóteses sobre um coeficiente, prefira o t: ele também permite testes unilaterais.

### Lição 4.14: restrições lineares gerais (seção 4.5, base HPRICE1)

`price` = preço de venda da casa; `assess` = valor que a prefeitura avaliou antes da venda (para cobrar imposto); `lotsize` = área do terreno; `sqrft` = área construída; `bdrms` = quartos. Se a avaliação é "racional", então β_assess = 1 (avaliação 1% maior, preço 1% maior) e, dada a avaliação, as outras variáveis não acrescentam nada (β = 0). São 4 restrições.

```
    np.log(assess): coef 1,0431   EP 0,1514
   np.log(lotsize): coef 0,0074   EP 0,0386
     np.log(sqrft): coef -0,1032   EP 0,1384
             bdrms: coef 0,0338   EP 0,0221
SQR restrito = 1,880   SQR irrestrito = 1,822   n = 88
F = 0,668  (statsmodels: 0,668)   crítico 5% F(4, 83) = 2,48   p-valor = 0,616
```

Impondo H0, o modelo vira log(price) = β₀ + 1·log(assess) + u, ou seja, **log(price) − log(assess) = β₀ + u**. Esse é o restrito. Como a variável dependente mudou, os R² não são comparáveis: **só a forma SQR serve** aqui.

| Número | O que quer dizer |
|---|---|
| 1,043 | Elasticidade preço-avaliação, perto de 1 |
| 1,880 e 1,822 | Impor as 4 restrições quase não piora o ajuste |
| **0,668** | Muito abaixo de 2,48 |
| 0,616 | Não rejeitamos H0: os dados são compatíveis com avaliações racionais |

### Lição 4.15: como apresentar os resultados (Exemplo 4.10, base MEAP93)

Professores aceitam salário menor em troca de mais benefícios (plano de saúde, previdência)? `salary` = salário médio anual; `benefits` = benefícios médios; a variável principal é b/s = benefits/salary. Se a troca for de 1 por 1, β_b/s = −1.

```
Variável dependente: log(salary)           (1)         (2)         (3)
benefícios/salário                     -0,8254     -0,6048     -0,5893
                                      (0,1999)    (0,1654)    (0,1649)
log(enroll)                                  —      0,0874      0,0881
                                                  (0,0073)    (0,0073)
log(staff)                                   —     -0,2220     -0,2183
                                                  (0,0501)    (0,0500)
droprate                                     —           —     -0,0003
                                                              (0,0016)
gradrate                                     —           —      0,0010
                                                              (0,0007)
intercepto                             10,5232     10,8438     10,7385
                                      (0,0416)    (0,2516)    (0,2583)
Observações                                408         408         408
R²                                       0,040       0,353       0,361
```

Esse é o **formato padrão de artigo**: cada coluna é um modelo; o erro-padrão vem entre parênteses embaixo do coeficiente; no pé ficam n e R². Com isso, o leitor faz qualquer teste t ou IC sozinho.

| Número | O que quer dizer |
|---|---|
| −0,825 (coluna 1) | Sem controles. t para H0: β = −1 é (−0,825 + 1)/0,200 = 0,87: não rejeitamos a troca de 1 por 1 |
| −0,589 (coluna 3) | Com tamanho da escola (`enroll`, `staff`) e qualidade (`droprate` = evasão, `gradrate` = conclusão) constantes: benefícios 10 pontos percentuais maiores (em relação ao salário) → salário **~5,9% menor** |
| t = 2,49 | (−0,589 + 1)/0,165. Agora rejeitamos β = −1: a troca existe, mas é menor que 1 por 1 |
| (0,1649) | O coeficiente é 3,6 erros-padrão abaixo de zero: significante |
| 0,040 → 0,361 | Os controles explicam muito do salário; e mudam a conclusão sobre a troca. Por isso se mostram várias colunas |

---

## 6. As hipóteses, em uma página

O capítulo 4 acrescenta **uma** hipótese às cinco dos capítulos 2 e 3:

| Hipótese | Em palavras | Para que serve |
|---|---|---|
| RLM.1 a RLM.4 | Linear nos parâmetros; amostra aleatória; sem colinearidade perfeita; média condicional zero, E(u \| x) = 0 | MQO **não viesado** |
| RLM.5 | Homoscedasticidade: variância do erro igual para todo x | Fórmula do erro-padrão correta; MQO é o melhor estimador linear não viesado (Gauss-Markov) |
| **RLM.6** | **Normalidade**: u tem distribuição normal, independente dos x, com média 0 e variância σ² | t e F seguem **exatamente** as distribuições t e F, em qualquer tamanho de amostra |

As seis juntas são as **hipóteses do modelo linear clássico** (MLC). Sob elas, o MQO é o melhor estimador não viesado, linear ou não.

**E se o erro não for normal?** Salários, por exemplo, não têm distribuição normal (por isso usamos log). Em amostras grandes, os testes t e F continuam valendo de forma aproximada, pelo teorema central do limite. É o assunto do capítulo 5. Já se RLM.5 falhar (heteroscedasticidade), os erros-padrão ficam errados e os testes também; o capítulo 8 mostra como corrigir. E se RLM.4 falhar, o coeficiente é viesado e nenhum teste salva: estaremos testando a hipótese certa sobre o número errado.

---

## 7. Receita: qual teste usar

| Pergunta | Exemplo | Ferramenta |
|---|---|---|
| Uma variável importa? | A experiência afeta o salário? | t = β̂/ep, bilateral (ou unilateral, se a teoria prevê o sinal) |
| Um coeficiente é igual a um número? | A elasticidade é 1? | t = (β̂ − a)/ep |
| Qual a faixa plausível do efeito? | Elasticidade P&D-vendas | IC: β̂ ± c·ep |
| Dois coeficientes são iguais? | jc vale o mesmo que univ? | t de θ = β₁ − β₂ (reparametrize) |
| Várias variáveis importam juntas? | As 3 medidas de desempenho | F de exclusão (com a mesma amostra nos dois modelos) |
| Alguma variável do modelo importa? | O modelo explica algo? | F da regressão |
| Restrições com valores diferentes de zero | β_assess = 1 e as outras = 0 | F na forma SQR |

**Checklist para relatar um resultado:** (1) o coeficiente, na unidade certa; (2) o erro-padrão ou o IC; (3) se é significante, e a que nível; (4) se o tamanho importa na prática.

---

## 8. Exercícios

Os exercícios 1 a 6 são exercícios em computador do capítulo 4 do livro. A numeração (C1, C2, C3, C5, C6 e C8) foi assumida a partir da edição em inglês e ainda não foi conferida com a 7ª edição em português; se algum não bater com o seu exemplar, avise. Os enunciados seguem os do livro, com palavras próprias. Tente resolver sozinho, em Python, antes de rodar `python codigo/04_exercicios_gabarito.py`.

Dicas de código: `m = smf.ols("y ~ x1 + x2", data=d).fit()`; `m.summary()` mostra tudo; `m.f_test("x1 = 0, x2 = 0")` faz um teste F; `m.conf_int()` dá os ICs de 95%; `m.cov_params()` dá as variâncias e covariâncias.

### Exercício 1 (cap. 4, C1). Base VOTE1

Eleições para a Câmara dos EUA em 1988. `voteA` = % dos votos do candidato A; `expendA` e `expendB` = gastos de campanha de A e de B (mil US$); `prtystrA` = % de votos do partido de A na eleição presidencial anterior (força do partido).

Modelo: voteA = β₀ + β₁ log(expendA) + β₂ log(expendB) + β₃ prtystrA + u.

(i) Como se interpreta β₁? (ii) Escreva a hipótese nula de que um aumento de 1% nos gastos de A é compensado por um aumento de 1% nos gastos de B. (iii) Estime o modelo. Os gastos de A afetam o resultado? E os de B? Dá para usar esses resultados para testar (ii)? (iv) Reescreva o modelo para obter diretamente o t da hipótese em (ii). O que você conclui?

<details><summary>Resposta</summary>

(i) Gastos de A 1% maiores → β₁/100 pontos percentuais a mais de votos para A, com os gastos de B e a força do partido constantes. (ii) H0: β₁ + β₂ = 0 (ou β₂ = −β₁). (iii) β̂₁ = 6,08 (t = 15,9) e β̂₂ = −6,62 (t = −17,5): os dois são muito significantes. Gastos de A 10% maiores → +0,61 ponto. Os t individuais não testam (ii), porque a hipótese envolve os dois coeficientes ao mesmo tempo. (iv) Como β₁ log(A) + β₂ log(B) = (β₁ + β₂) log(A) + β₂ [log(B) − log(A)], regrida voteA em log(expendA), log(expendB) − log(expendA) e prtystrA: o coeficiente de log(expendA) é θ = β₁ + β₂ = −0,53, com EP 0,53 e t = −1,00 (p = 0,32). Não rejeitamos H0: os efeitos dos gastos dos dois candidatos são iguais e opostos.
</details>

### Exercício 2 (cap. 4, C2). Base LAWSCH85

Faculdades de Direito dos EUA. `salary` = salário inicial mediano dos formados; `LSAT` = nota mediana no exame de admissão; `GPA` = nota média mediana da graduação; `libvol` = volumes na biblioteca; `cost` = custo anual; `rank` = posição no ranking (1 = a melhor).

Modelo: log(salary) = β₀ + β₁ LSAT + β₂ GPA + β₃ log(libvol) + β₄ log(cost) + β₅ rank + u.

(i) Teste H0: o ranking não afeta o salário inicial. (ii) LSAT e GPA são significantes individualmente? E em conjunto? (iii) Teste se `clsize` (tamanho da turma) e `faculty` (número de professores) devem entrar no modelo. (iv) Que fatores podem influenciar o ranking e não estão no modelo?

<details><summary>Resposta</summary>

(i) β̂_rank = −0,0033, t = −9,54: rejeitamos H0 com folga. Cada posição pior → salário 0,33% menor; 20 posições → cerca de 7%. (ii) LSAT: t = 1,17 (p = 0,24), não significante. GPA: t = 2,75 (p = 0,007), significante. Juntos: F = 9,95, p < 0,0001. (iii) Cuidado com a amostra: há dados faltando em clsize e faculty, então estime os dois modelos nas mesmas 131 faculdades. F = 0,95, p = 0,39: não rejeitamos H0; essas variáveis não acrescentam nada. (iv) Reputação dos professores, produção acadêmica, rede de ex-alunos, região, taxa de aprovação no exame da Ordem.
</details>

### Exercício 3 (cap. 4, C3). Base HPRICE1

Modelo: log(price) = β₀ + β₁ sqrft + β₂ bdrms + u, com `sqrft` em pés quadrados (1 pé² ≈ 0,093 m²).

(i) Seja θ₁ a variação percentual do preço quando se acrescenta um quarto de 150 pés². Escreva θ₁ em função dos β e estime. (ii) Escreva β₂ em função de θ₁ e β₁ e substitua no modelo. (iii) Use (ii) para obter o erro-padrão de θ̂₁ e um IC de 95%.

<details><summary>Resposta</summary>

(i) O quarto novo aumenta sqrft em 150 e bdrms em 1: θ₁ = 150β₁ + β₂ = 150 × 0,000379 + 0,0289 = 0,0858, ou seja, preço ~8,6% maior. (ii) β₂ = θ₁ − 150β₁ → log(price) = β₀ + β₁(sqrft − 150·bdrms) + θ₁·bdrms + u. (iii) Regredindo log(price) em (sqrft − 150·bdrms) e bdrms, o coeficiente de bdrms é θ̂₁ = 0,0858 com EP 0,0268. IC 95%: [0,033 ; 0,139], de 3,3% a 13,9%.
</details>

### Exercício 4 (cap. 4, C5). Base MLB1

(i) Tire `rbisyr` do modelo da Lição 4.10. O que acontece com a significância de `hrunsyr`? E com o tamanho do coeficiente? (ii) Acrescente `runsyr` (corridas por ano = runs/years), `fldperc` (aproveitamento defensivo) e `sbasesyr` (bases roubadas por ano = sbases/years). Quais são significantes individualmente? (iii) Teste a significância conjunta de bavg, fldperc e sbasesyr.

<details><summary>Resposta</summary>

(i) O coeficiente de hrunsyr passa de 0,0144 para 0,0359 (um *home run* por ano a mais → salário ~3,6% maior) e o t vai de 0,90 para 4,96. Sem a variável "gêmea", hrunsyr leva o crédito todo. (ii) runsyr (t = 3,43) e hrunsyr (t = 2,69) são significantes; bavg, fldperc e sbasesyr não. (iii) F = 0,69, p = 0,56: não rejeitamos H0.
</details>

### Exercício 5 (cap. 4, C6). Base WAGE2

Modelo: log(wage) = β₀ + β₁ educ + β₂ exper + β₃ tenure + u.

(i) Escreva a hipótese de que um ano a mais de experiência geral no mercado vale o mesmo que um ano a mais na empresa atual, e teste-a. (ii) Dê um IC de 95% para θ = β₂ − β₃.

<details><summary>Resposta</summary>

(i) H0: β₂ = β₃. Com θ = β₂ − β₃, troque tenure por (exper + tenure): o coeficiente de exper vira θ̂ = 0,0020, EP 0,0047, t = 0,41 (p = 0,68). Não rejeitamos H0. (ii) [−0,0074 ; 0,0113]: contém zero, de acordo com (i). Um ano de experiência e um ano de empresa valem cerca de 1,3% a 1,5% de salário cada.
</details>

### Exercício 6 (cap. 4, C8). Base 401KSUBS

Use só os domicílios de uma pessoa (`fsize == 1`). `nettfa` = riqueza financeira líquida e `inc` = renda anual, ambas em mil dólares; `age` = idade.

(i) Quantos domicílios de uma pessoa há? (ii) Estime nettfa = β₀ + β₁ inc + β₂ age + u e interprete os coeficientes. Algum surpreende? (iii) O intercepto tem interpretação útil? (iv) Teste H0: β₂ = 1 contra H1: β₂ < 1, a 1%. (v) Rode a regressão simples de nettfa em inc. O coeficiente muda muito? Por quê?

<details><summary>Resposta</summary>

(i) 2.017. (ii) nettfa = −43,04 + 0,799 inc + 0,843 age. Com a mesma idade, US$ 1.000 a mais de renda → US$ 799 a mais de riqueza; com a mesma renda, 1 ano a mais de idade → US$ 843 a mais. Sinais esperados. (iii) −43,04 é a riqueza prevista para renda e idade zero: ninguém na amostra está perto disso. (iv) t = (0,843 − 1)/0,092 = −1,71; p unilateral = 0,044. Não rejeitamos a 1% (rejeitaríamos a 5%). (v) 0,821 contra 0,799: quase igual. Pela fórmula do viés de variável omitida, isso acontece porque renda e idade quase não têm correlação nesta amostra (0,039).
</details>

### Perguntas para pensar (sem código)

1. Um estudo diz "o efeito não foi estatisticamente significante, portanto não existe". O que está errado?
2. Com 1 milhão de observações, quase todo coeficiente é significante. Isso é bom ou ruim? O que você olharia?
3. Por que não basta olhar os t individuais para decidir se um grupo de variáveis importa?
4. Um IC de 95% para o retorno da educação é [0,05 ; 0,09]. Escreva uma frase correta e uma errada sobre ele.

<details><summary>Respostas</summary>

1. "Não rejeitar" não é "provar que é zero". Pode ser que o efeito exista e a amostra seja pequena ou ruidosa (como no JTRAIN). Olhe o IC: se ele inclui valores grandes, o estudo simplesmente não é informativo.
2. É bom ter precisão, mas aí o t perde importância: a pergunta vira o tamanho do efeito (como no 401K). Olhe o coeficiente em unidades que façam sentido e o IC.
3. Por causa da multicolinearidade: variáveis que andam juntas dividem o crédito, e cada t fica pequeno mesmo quando o conjunto importa (Lição 4.10). O F testa o conjunto.
4. Correta: "se repetíssemos o estudo muitas vezes, 95% dos intervalos calculados assim conteriam o retorno verdadeiro" ou "não rejeitamos, a 5%, qualquer valor entre 5% e 9%". Errada: "há 95% de probabilidade de o retorno estar entre 5% e 9%".
</details>

---

## 9. Onde isso aparece no artigo de Botelho, Madeira e Rangel

O projeto final do laboratório é a replicação de [Botelho, Madeira e Rangel (2015)](../../artigos/botelho-madeira-rangel-2015-discriminacao-notas/GUIA.md), que pergunta se professores dão notas menores a alunos negros. Com o capítulo 4 você já lê as tabelas do artigo:

- **Coeficiente e erro-padrão entre parênteses (Lição 4.15).** As tabelas seguem exatamente o formato do Exemplo 4.10: cada coluna é uma especificação, com mais controles da esquerda para a direita.
- **Teste t e estrelas.** A diferença de notas entre alunos negros e brancos, com a prova cega como controle, fica entre −0,094 e −0,040 desvio-padrão. As estrelas (\*, \*\*, \*\*\*) dizem se rejeitam β = 0 a 10%, 5% ou 1%.
- **Significância estatística × econômica (seção 3).** Com dezenas de milhares de alunos, até efeitos pequenos são significantes. O artigo precisa argumentar que o tamanho importa: algo como 0,05 DP de nota a menos para o mesmo desempenho.
- **O que ainda falta.** Os erros-padrão do artigo são "agrupados" (*clustered*) por turma ou escola, porque alunos da mesma turma têm erros parecidos e RLM.2 e RLM.5 não valem. Isso vem nos capítulos 8 (heteroscedasticidade) e 13-14 (dados em painel).

---

## 10. Glossário

| Termo em português | Em inglês | Significado |
|---|---|---|
| Hipótese nula | null hypothesis | A afirmação testada, que fica de pé até prova em contrário (H0) |
| Hipótese alternativa | alternative hypothesis | O que aceitamos se rejeitarmos H0 (H1) |
| Teste unilateral | one-sided / one-tailed test | H1 diz o sinal do efeito (β > 0 ou β < 0) |
| Teste bilateral | two-sided / two-tailed test | H1: β ≠ 0 |
| Estatística t | t statistic | (β̂ − a)/ep(β̂): distância à hipótese, em erros-padrão |
| Distribuição t de Student | Student's t distribution | Curva que a estatística t segue sob H0 e RLM.1-6 |
| Valor crítico | critical value | A linha de corte da regra de rejeição |
| Nível de significância | significance level | Probabilidade de rejeitar H0 quando ela é verdadeira (α) |
| Erro tipo I | Type I error | Rejeitar H0 verdadeira |
| Erro tipo II | Type II error | Não rejeitar H0 falsa |
| p-valor | p-value | Menor α em que H0 seria rejeitada; probabilidade de um resultado tão extremo se H0 fosse verdadeira |
| Estatisticamente significante | statistically significant | Rejeitamos β = 0 ao nível escolhido |
| Significância econômica / prática | economic / practical significance | O tamanho do efeito importa no mundo real |
| Intervalo de confiança | confidence interval | β̂ ± c·ep(β̂): faixa de valores plausíveis |
| Reparametrizar | reparameterize | Reescrever o modelo para que um coeficiente seja a combinação que queremos testar |
| Restrições de exclusão | exclusion restrictions | H0 de que um grupo de variáveis tem coeficientes zero |
| Modelo restrito / irrestrito | restricted / unrestricted model | O modelo com H0 imposta / o modelo completo |
| Estatística F | F statistic | Compara a SQR (ou o R²) dos modelos restrito e irrestrito |
| Significância geral da regressão | overall significance of the regression | Teste F de que todos os coeficientes, menos o intercepto, são zero |
| Conjuntamente significantes | jointly significant | O teste F rejeita que um grupo de coeficientes seja todo zero |
| Normalidade | normality | Hipótese RLM.6: u tem distribuição normal |
| Hipóteses do modelo linear clássico (MLC) | classical linear model (CLM) assumptions | RLM.1 a RLM.6 |
| Covariância | covariance | Medida de como duas estimativas variam juntas; entra no ep de β̂₁ − β̂₂ |

---

## 11. Mapa: guia × livro

| Lição do guia | Seção do livro | Exemplo ou exercício do livro |
|---|---|---|
| 4.1 | 4.1 | Hipótese RLM.6, Teorema 4.1 (distribuição t) |
| 4.2 | 4.2 | Exemplo 4.1 (WAGE1) |
| 4.3 | 4.2 | Exemplo 4.3 (GPA1); p-valores |
| 4.4 | 4.2 | Exemplo 4.2 (MEAP93) |
| 4.5 | 4.2 | Exemplos 4.4 (CAMPUS) e 4.5 (HPRICE2) |
| 4.6 | 4.2 | Exemplos 4.6 (401K) e 4.7 (JTRAIN); significância econômica |
| 4.7, 4.8 | 4.3 | Exemplo 4.8 (RDCHEM); intervalos de confiança |
| 4.9 | 4.4 | Teste de uma combinação linear (TWOYEAR) |
| 4.10, 4.12, 4.13 | 4.5 | Restrições de exclusão (MLB1); forma R²; significância geral; relação t e F |
| 4.11 | 4.5 | Exemplo 4.9 (BWGHT) |
| 4.14 | 4.5 | Restrições lineares gerais (HPRICE1) |
| 4.15 | 4.6 | Exemplo 4.10 (MEAP93); como relatar resultados |
| Seção 6 | 4.1 | Hipóteses do modelo linear clássico |
| Exercícios 1 a 6 | Cap. 4 | Exercícios em computador C1, C2, C3, C5, C6, C8 |

**Próximo passo da trilha:** capítulo 7 (variáveis binárias, as *dummies*), que permite comparar grupos, como homens e mulheres ou alunos negros e brancos. O capítulo 5 (assintótica), que explica por que os testes valem sem normalidade em amostras grandes, pode ser lido de passagem.
