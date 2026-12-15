# Guia de estudo: regressão simples e múltipla (Wooldridge, capítulos 2 e 3)

Este é o segundo passo da trilha do laboratório, depois do [capítulo 1](../cap01-introducao/GUIA.md) (tipos de dados, causalidade e *ceteris paribus*). Ele cobre os capítulos 2 e 3 de *Introdução à Econometria: Uma Abordagem Moderna*, de Jeffrey Wooldridge (7ª edição, tradução da Cengage), e usa as bases de dados do próprio livro. Não é preciso saber nada de econometria para começar: todo termo é explicado na primeira vez que aparece e todo número vem com o que ele quer dizer.

**Como usar.** Leia o capítulo do livro e este guia lado a lado. Cada seção do guia mostra a saída de um script e explica cada número. Rode os scripts e confira:

```bash
pip install -r requirements.txt   # na raiz do repositório
cd wooldridge/cap02-03-regressao
python codigo/01_regressao_simples.py      # capítulo 2
python codigo/02_regressao_multipla.py     # capítulo 3
python codigo/03_vies_variavel_omitida.py  # capítulo 3, seção 3.3
python codigo/04_exercicios_gabarito.py    # gabarito dos exercícios (rode depois de tentar!)
```

Nos scripts, cada resultado vem seguido de linhas que começam com `->`. Elas dizem, em português, o que o número significa. A saída completa de tudo está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

Sempre que um resultado for um exemplo do livro, o guia diz qual (por exemplo, "Exemplo 2.4"). Os números devem bater com o livro, a menos de arredondamento.

## Sumário

1. [Antes de começar: vocabulário mínimo](#1-antes-de-começar-vocabulário-mínimo)
2. [Capítulo 2: a regressão simples](#2-capítulo-2-a-regressão-simples)
3. [Capítulo 3: a regressão múltipla](#3-capítulo-3-a-regressão-múltipla)
4. [Viés de variável omitida (seção 3.3)](#4-viés-de-variável-omitida-seção-33)
5. [As hipóteses, em uma página](#5-as-hipóteses-em-uma-página)
6. [Exercícios](#6-exercícios)
7. [Onde isso aparece no artigo de Botelho, Madeira e Rangel](#7-onde-isso-aparece-no-artigo-de-botelho-madeira-e-rangel)
8. [Glossário](#8-glossário)
9. [Mapa: guia × livro](#9-mapa-guia--livro)

---

## 1. Antes de começar: vocabulário mínimo

**Base de dados.** Uma tabela. Cada linha é uma **observação** (uma pessoa, uma empresa, uma casa) e cada coluna é uma **variável** (salário, anos de estudo...). O número de linhas se chama **n**, o tamanho da amostra.

**Média.** Soma dos valores dividida por n. Escrevemos a média de y como ȳ ("y barra").

**Desvio-padrão (DP).** O quanto os valores costumam se afastar da média. Se o salário médio é US$ 5,90 e o DP é US$ 3,69, um salário "típico" fica uns US$ 3,69 acima ou abaixo de 5,90.

**Correlação.** Um número entre −1 e 1 que diz se duas variáveis andam juntas. Positiva: quando uma sobe, a outra tende a subir. Negativa: quando uma sobe, a outra tende a cair. Zero: não há relação *linear*.

**Logaritmo (log).** Neste livro, log é sempre o logaritmo natural. O que importa saber: uma **diferença de 0,01 no log é, aproximadamente, uma diferença de 1%** no valor original. É por isso que regressões com log falam em porcentagem.

**Ponto percentual × por cento.** Se a adesão a um plano passa de 80% para 84%, ela subiu **4 pontos percentuais** (84 − 80), que é **5%** de aumento (4 ÷ 80). Os dois são usados neste guia; repare em qual.

---

## 2. Capítulo 2: a regressão simples

### A ideia

Queremos saber como uma variável **y** muda quando outra variável **x** muda. O livro escreve o modelo assim:

$$y = \beta_0 + \beta_1 x + u$$

- **y** é a **variável dependente** (a que queremos explicar). Exemplo: salário por hora.
- **x** é a **variável independente** ou **explicativa**. Exemplo: anos de estudo.
- **β₁** (beta um) é a **inclinação**: quanto y muda, em média, quando x aumenta 1 unidade e o resto fica igual.
- **β₀** (beta zero) é o **intercepto**: o valor de y quando x = 0.
- **u** é o **erro**: tudo que afeta y e não está em x (habilidade, sorte, região, saúde...).

As letras gregas (β) são os valores **verdadeiros**, que nunca conhecemos. Com uma amostra, calculamos **estimativas** deles, que levam um chapéu: β̂₀ e β̂₁. O método mais usado é o **MQO** (mínimos quadrados ordinários): ele escolhe a reta que deixa a soma dos erros ao quadrado a menor possível.

### Lição 2.1: conhecendo os dados (base WAGE1)

```
Pessoas na base: 526
Salário por hora (wage): média US$ 5,90, mínimo 0,53, máximo 24,98
Anos de estudo (educ):    média 12,56 anos, mínimo 0, máximo 18
```

| Número | O que quer dizer |
|---|---|
| 526 | Trabalhadores americanos entrevistados em 1976 (n = 526) |
| US$ 5,90 | Salário médio **por hora**, em dólares de 1976 |
| 0,53 e 24,98 | O menor e o maior salário por hora da amostra: a variação é enorme |
| 12,56 anos | Escolaridade média. Nos EUA, 12 anos = ensino médio completo; 16 = faculdade |
| 0 e 18 | Há quem não estudou nada e quem fez pós-graduação |

### Lição 2.2: a reta de MQO, feita à mão (Exemplo 2.4 do livro)

O MQO tem uma fórmula simples para a reta:

$$\hat\beta_1 = \frac{\sum (x_i - \bar x)(y_i - \bar y)}{\sum (x_i - \bar x)^2} \qquad \hat\beta_0 = \bar y - \hat\beta_1 \bar x$$

Em palavras: a inclinação é "o quanto x e y variam juntos" dividido por "o quanto x varia sozinho". O script calcula isso com somas e confere com o pacote `statsmodels`:

```
Inclinação  b1 = ... = 0,5414
Intercepto  b0 = média y - b1 * média x = 5,896 - 0,5414 * 12,563 = -0,9049
Equação estimada: salário previsto = -0,90 + 0,54 * educ
```

| Número | O que quer dizer |
|---|---|
| **0,54** (inclinação) | Cada ano a mais de estudo está associado a **US$ 0,54 a mais por hora**, em média. Comparado ao salário médio de US$ 5,90, é cerca de 9% por ano de estudo. |
| **−0,90** (intercepto) | Salário previsto para quem tem **zero** anos de estudo. É negativo, o que é absurdo. Só 2 pessoas da base têm educ = 0: a reta não tem informação nessa região. **Não interprete interceptos fora da faixa dos dados.** |

![Reta de MQO](resultados/fig1_reta_mqo.png)

Cada ponto da figura é uma pessoa. A reta vermelha é a de MQO. Ela passa pelo meio da nuvem e pelo ponto preto, o ponto das médias (12,56 anos; US$ 5,90).

### Cuidado com a palavra "efeito": o que quer dizer "u não ter relação com x"

A inclinação diz que pessoas com mais estudo ganham mais. Isso não garante que *estudar* faça a pessoa ganhar mais. Para entender a diferença, olhe de novo para o u.

**O que é o u.** Na fórmula salário = β₀ + β₁·educ + u, o u é uma "caixa" com tudo que afeta o salário e não é educação: habilidade, esforço, contatos da família, sorte, a cidade onde a pessoa mora. Nós não vemos o que está dentro dessa caixa.

**O que a regressão faz.** Ela compara pessoas com pouco estudo e pessoas com muito estudo, e atribui a diferença de salário à educação. Essa comparação só é justa se os dois grupos forem parecidos em todo o resto, ou seja, no que está dentro do u.

**Quando dá errado.** Imagine um mundo em que estudar não aumenta o salário em nada. Mesmo assim, as pessoas mais habilidosas tendem a estudar mais (acham a escola mais fácil) e também a ganhar mais (por serem habilidosas). Quem tem 16 anos de estudo ganha mais do que quem tem 8, mas não por causa do estudo: esse grupo tem, em média, mais habilidade. A regressão encontra uma inclinação positiva e dá o crédito à educação, quando ele é da habilidade.

É isso que quer dizer "u tem relação com x": o que está escondido no erro (habilidade) muda junto com a variável estudada (educação). Quando isso acontece, a inclinação mistura o efeito da educação com o efeito do que veio junto com ela.

**Quando dá certo.** Agora imagine que os anos de estudo fossem decididos no cara ou coroa. Quem estudou 16 anos e quem estudou 8 teriam, em média, a mesma habilidade, a mesma família e a mesma sorte, porque a moeda não escolhe pessoas habilidosas. O u não teria relação com x, e a diferença de salário seria só da educação. Por isso experimentos com sorteio são o padrão-ouro.

| Situação | Quem tem mais estudo também tem... | A inclinação mede |
|---|---|---|
| Estudo decidido por sorteio | a mesma habilidade média que os outros | só o efeito da educação |
| Estudo escolhido pelas pessoas | mais habilidade, em média | efeito da educação + efeito da habilidade que veio junto |

O livro escreve essa condição como E(u | x) = 0: "a média do u é a mesma para qualquer valor de x". É a **hipótese RLS.4** (seção 5). Ela nunca pode ser conferida nos dados, porque não vemos o u; só dá para argumentar sobre ela.

**Nos números deste guia.** Na Lição 4.1, sem levar em conta o QI, cada ano de estudo parece valer 6,0% de salário. Comparando pessoas com o mesmo QI, vale 3,9%. Os 2,1 pontos de diferença eram habilidade "disfarçada" de educação: o QI estava dentro do u e andava junto com a educação. A seção 4 mostra como medir o tamanho desse problema.

### Lição 2.3: valores previstos e resíduos

Para cada pessoa, a reta dá um **valor previsto** (ŷ, "y chapéu"). A diferença entre o valor real e o previsto é o **resíduo** (û):

```
Primeira pessoa: educ = 11, salário real US$ 3,10, previsto US$ 5,05, resíduo -1,95
Soma de todos os resíduos: 0,0000000000
Correlação entre educ e resíduo: 0,0000000000
Reta avaliada na média de educ: 5,8961  |  média do salário: 5,8961
```

| Número | O que quer dizer |
|---|---|
| 5,05 | −0,90 + 0,54 × 11: o salário que a reta prevê para quem estudou 11 anos |
| −1,95 | 3,10 − 5,05: esta pessoa ganha US$ 1,95 por hora **a menos** que a reta prevê para alguém com a mesma educação |
| 0,000... (soma) | Os resíduos somam zero. Sempre. |
| 0,000... (correlação) | Os resíduos não têm correlação com x. Sempre. |
| 5,8961 = 5,8961 | A reta passa pelo ponto das médias. Sempre. |

As três últimas linhas não são descobertas sobre os salários: são **propriedades algébricas do MQO**, que valem em qualquer base. Não confunda o **resíduo** (û, que calculamos) com o **erro** (u, que nunca observamos). O resíduo ter correlação zero com x não prova que o erro também tenha.

### Lição 2.4: R², o grau de ajuste

A variação total de y se divide em duas partes: a que a reta explica e a que sobra.

```
SQT (variação total do salário)   = 7.160,4
SQE (variação explicada pela reta) = 1.179,7
SQR (variação que sobra no resíduo) = 5.980,7
SQE + SQR = 7.160,4   R² = SQE/SQT = 0,165
```

| Termo | Fórmula | O que mede |
|---|---|---|
| SQT, soma dos quadrados total | Σ(yᵢ − ȳ)² | Quanto os salários variam em torno da média |
| SQE, soma dos quadrados explicada | Σ(ŷᵢ − ȳ)² | Quanto os salários *previstos* variam: a parte que a educação explica |
| SQR, soma dos quadrados dos resíduos | Σûᵢ² | A parte que sobra |
| **R² = 0,165** | SQE ÷ SQT | A educação explica **16,5%** da variação dos salários. Os outros 83,5% vêm de fatores fora do modelo. |

**R² baixo não é defeito.** Ele diz que o salário depende de muita coisa além do estudo, o que é óbvio. Não diz que a inclinação está errada. Uma regressão pode ter R² baixo e estimar bem um efeito, e ter R² alto e estar enviesada.

### Lição 2.5: unidades de medida (seção 2.4 do livro)

```
Salário em dólares, educ em anos:   inclinação 0,5414  R² 0,165
Salário em CENTAVOS, educ em anos:  inclinação 54,14  R² 0,165
Salário em dólares, educ em MESES:  inclinação 0,0451  R² 0,165
```

- Multiplicar **y** por 100 (dólares → centavos) multiplica a inclinação por 100: 54,14 centavos = US$ 0,54. Mesma coisa, outra unidade.
- Multiplicar **x** por 12 (anos → meses) divide a inclinação por 12: US$ 0,045 por *mês* de estudo × 12 = US$ 0,54 por ano.
- O **R² não muda**: a relação é a mesma, só a régua mudou.

Moral: antes de interpretar qualquer coeficiente, descubra a unidade de y e de x. O exercício 7 pratica isso com a base de salários de presidentes de empresas (Exemplo 2.3).

### Lição 2.6: logaritmos e porcentagens (Exemplos 2.10 e 2.11)

```
log(salário) = 0,584 + 0,0827 * educ     R² 0,186
Base CEOSAL1 (209 presidentes de empresas): log(salário) = 4,822 + 0,257 * log(vendas)
```

| Número | O que quer dizer |
|---|---|
| **0,0827** | Com log no y, multiplique por 100: cada ano de estudo está associado a um salário **cerca de 8,3% maior**. É o "retorno da educação". A conta exata é e^0,0827 − 1 = 8,6%; a aproximação é boa para coeficientes pequenos. |
| 0,584 | log do salário previsto para educ = 0. Como antes, sem interpretação útil. |
| **0,257** | Com log nos dois lados, o coeficiente é uma **elasticidade**: vendas **1%** maiores estão associadas a um salário do presidente **0,26%** maior. Vendas 10% maiores, salário cerca de 2,6% maior. |

Por que usar log? Na versão sem log, cada ano de estudo soma US$ 0,54 para todo mundo. Na versão com log, soma 8,3%: em dólares, isso é mais para quem já ganha mais, o que combina melhor com como salários funcionam. Resumo das quatro formas (Tabela 2.3 do livro):

| Modelo | y | x | Leitura de β₁ |
|---|---|---|---|
| nível-nível | y | x | +1 unidade de x → +β₁ unidades de y |
| log-nível | log(y) | x | +1 unidade de x → +(100·β₁)% em y |
| nível-log | y | log(x) | +1% em x → +(β₁/100) unidades de y |
| log-log | log(y) | log(x) | +1% em x → +β₁% em y (elasticidade) |

### Lição 2.7: o MQO é não viesado (seção 2.5)

Numa amostra real, nunca sabemos o β verdadeiro. Numa **simulação**, nós mesmos criamos os dados, então sabemos. O script cria 2.000 amostras de 100 pessoas com inclinação verdadeira igual a 0,5 e um erro sem nenhuma relação com x:

```
Inclinação verdadeira: 0,500
Média das 2000 estimativas: 0,498   desvio-padrão: 0,107
Menor e maior estimativa: 0,108 e 0,860
```

| Número | O que quer dizer |
|---|---|
| 0,108 e 0,860 | Uma amostra isolada pode errar muito: o azar existe |
| **0,498** | Mas a **média** das estimativas é praticamente 0,5. O MQO não erra sistematicamente para nenhum lado. Isso é ser **não viesado**. |
| 0,107 | O quanto uma estimativa costuma se afastar da verdade. Numa amostra real, isso é estimado pelo **erro-padrão** |

![Simulação](resultados/fig2_simulacao_nao_viesado.png)

"Não viesado" é uma propriedade do *método*, não de uma estimativa específica. E ela depende de hipóteses (seção 5), principalmente de o erro não ter relação com x.

### Lição 2.8: erro-padrão da inclinação (seção 2.5)

```
sigma-chapéu = raiz(SQR / (n - 2)) = 3,378
erro-padrão da inclinação = sigma / raiz(soma[(x - média x)^2]) = 0,0532
```

| Número | O que quer dizer |
|---|---|
| σ̂ = 3,38 | O **erro-padrão da regressão**: a reta costuma errar o salário de uma pessoa em cerca de US$ 3,38 por hora. Divide-se por n − 2 (e não por n) porque gastamos 2 "graus de liberdade" estimando β₀ e β₁. |
| **0,053** | O **erro-padrão** da inclinação: com outra amostra, os US$ 0,54 poderiam mudar uns US$ 0,05 |
| 0,43 a 0,65 | Regra prática: estimativa ± 2 erros-padrão. Esse intervalo está longe de zero, então a associação não parece obra do acaso. O capítulo 4 transforma isso em testes formais. |

Pela fórmula, o erro-padrão é **menor** quando o erro é pequeno (σ̂ pequeno) e quando x varia bastante na amostra. Mais dados ajudam pelos dois lados.

---

## 3. Capítulo 3: a regressão múltipla

### A ideia

Agora y depende de várias variáveis:

$$y = \beta_0 + \beta_1 x_1 + \beta_2 x_2 + \dots + \beta_k x_k + u$$

A grande novidade é a interpretação: **β₁ é o efeito de x₁ mantendo x₂, ..., xₖ constantes**. Em latim, *ceteris paribus*, "tudo o mais igual". É como comparar pessoas que são iguais em tudo que está no modelo, menos em x₁.

### Lição 3.1: GPA na faculdade (Exemplo 3.1)

A base GPA1 tem 141 alunos de uma universidade americana. GPA é a média das notas, de 0 a 4. ACT é um exame de admissão parecido com o ENEM, de 1 a 36.

```
Só com ACT:      colGPA = 2,403 + 0,0271 ACT                     R² 0,043
Com hsGPA e ACT: colGPA = 1,286 + 0,453 hsGPA + 0,0094 ACT     R² 0,176
```

| Número | O que quer dizer |
|---|---|
| **0,453** (hsGPA) | Entre dois alunos com o **mesmo ACT**, o que tinha 1 ponto a mais de média no ensino médio tem, em média, 0,45 ponto a mais de média na faculdade. Grande, numa escala de 0 a 4. |
| **0,0094** (ACT) | Entre dois alunos com a **mesma média no ensino médio**, 10 pontos a mais no ACT estão associados a só 0,09 ponto a mais na faculdade. Quase nada. |
| 0,0271 | Sozinho, o ACT parecia valer quase **3 vezes** mais. A regressão simples dava ao ACT o crédito que era da nota do ensino médio, porque os dois andam juntos. |
| 1,286 | Previsão para hsGPA = 0 e ACT = 0. Ninguém na amostra está perto disso: sem interpretação. |
| 0,176 | Juntas, as duas variáveis explicam 17,6% da variação das notas na faculdade |

### Lição 3.2: o que "manter constante" quer dizer na conta (seção 3.2)

```
Passo 1: regredir ACT em hsGPA e guardar o resíduo (a parte do ACT que o hsGPA não prevê).
Passo 2: regredir colGPA nesse resíduo -> inclinação = 0,0094
Coeficiente do ACT na regressão múltipla             = 0,0094
```

Os dois números são **idênticos**. Isso mostra o que a regressão múltipla faz: ela usa só a parte de cada variável que *não* é explicada pelas outras. O resultado se chama **teorema de Frisch-Waugh-Lovell**, e o livro o apresenta como interpretação de "parcializar" (*partialling out*). É por isso que dizemos que a regressão "controla" pelas outras variáveis.

### Lição 3.3: a equação de salários (Exemplo 3.2)

```
log(salário) = 0,284 + 0,0920 educ + 0,0041 exper + 0,0221 tenure    n = 526, R² = 0,316
```

| Variável | Coeficiente | O que quer dizer (sempre com as outras duas constantes) |
|---|---|---|
| educ | 0,0920 | 1 ano a mais de estudo → salário **9,2%** maior. Na regressão simples eram 8,3%. |
| exper | 0,0041 | 1 ano a mais de experiência no mercado de trabalho → salário **0,41%** maior |
| tenure | 0,0221 | 1 ano a mais no emprego atual → salário **2,2%** maior |
| R² | 0,316 | As três juntas explicam 32% da variação do log do salário (contra 18,6% só com educ) |

**Mudando duas variáveis ao mesmo tempo.** Quem fica mais um ano na mesma empresa ganha 1 ano de exper *e* 1 de tenure. O efeito é a soma: 0,0041 + 0,0221 = 0,0262, ou seja, **2,6%**. A regressão múltipla permite essas contas porque cada coeficiente isola um efeito.

### Lição 3.4: o R² nunca cai (seção 3.2)

```
R² sem a variável inventada: 0,31601    R² ajustado: 0,31208
R² com a variável inventada: 0,31698    R² ajustado: 0,31173
```

O script sorteou números ao acaso e os colocou no modelo. O R² **subiu** (de 0,31601 para 0,31698) mesmo assim, porque o MQO sempre consegue usar uma variável a mais para encaixar um pouco melhor os dados *desta* amostra. Moral: **não escolha modelos pelo R²**. O **R² ajustado** desconta o número de variáveis e, aqui, caiu (0,31208 → 0,31173): sinal de que a variável não ajuda. O capítulo 6 trata dele.

### Lição 3.5: multicolinearidade (seção 3.4)

A variância de um coeficiente na regressão múltipla é

$$\text{Var}(\hat\beta_j) = \frac{\sigma^2}{SQT_j\,(1 - R^2_j)}$$

onde R²ⱼ é o R² da regressão de xⱼ nas **outras** variáveis explicativas. Quanto mais xⱼ é previsível pelas outras, maior a variância.

```
  educ: R²_j = 0,101   FIV = 1/(1 - R²_j) = 1,11   erro-padrão = 0,0073
 exper: R²_j = 0,323   FIV = 1/(1 - R²_j) = 1,48   erro-padrão = 0,0017
tenure: R²_j = 0,259   FIV = 1/(1 - R²_j) = 1,35   erro-padrão = 0,0031
```

| Número | O que quer dizer |
|---|---|
| R²ⱼ = 0,323 (exper) | 32% da variação da experiência é prevista por educação e tempo de empresa |
| FIV = 1,48 | O **fator de inflação da variância**: a variância do coeficiente de exper é 48% maior do que seria se exper não tivesse relação nenhuma com as outras. Pouco. |
| Todos < 2 | Há alguma sobreposição entre as variáveis, mas nada preocupante. Uma referência comum (arbitrária) é FIV acima de 10. |

**Multicolinearidade alta não causa viés**, só imprecisão (erros-padrão grandes). Já a **colinearidade perfeita**, quando uma variável é combinação exata das outras, impede o cálculo. O script coloca `educ` e `educ_meses = 12 × educ` no mesmo modelo: são 4 colunas, mas só 3 trazem informação nova (posto = 3). Não dá para mudar educ mantendo educ_meses constante. Isso viola a hipótese RLM.3.

### Lição 3.6: quanto o modelo erra e quanto o coeficiente pode variar

```
Graus de liberdade = n - k - 1 = 526 - 3 - 1 = 522
sigma-chapéu = raiz(SQR / gl) = 0,441
  educ: coeficiente 0,0920   erro-padrão 0,0073   coef ± 2 EP: [0,0774 ; 0,1067]
```

| Número | O que quer dizer |
|---|---|
| 522 | **Graus de liberdade**: observações (526) menos parâmetros estimados (3 coeficientes + intercepto) |
| 0,441 | Em log: o salário real costuma ficar, grosso modo, uns 44% acima ou abaixo do previsto. Pessoas iguais no papel ganham salários bem diferentes. |
| 0,0073 | Erro-padrão do retorno da educação |
| 7,7% a 10,7% | Faixa plausível para o retorno da educação, pela regra das 2 vezes o erro-padrão |

---

## 4. Viés de variável omitida (seção 3.3)

Este é o conceito mais importante dos dois capítulos, e é a preocupação central de quase todo artigo empírico, inclusive o de Botelho, Madeira e Rangel.

### Lição 4.1: o retorno da educação com e sem QI (base WAGE2)

A base WAGE2 tem 935 homens com uma variável rara: QI. Pense no QI como uma medida (imperfeita) de habilidade.

```
Regressão curta  (sem QI): log(salário) = 5,973 + 0,0598 educ
Regressão longa  (com QI): log(salário) = 5,658 + 0,0391 educ + 0,0059 IQ
```

| Número | O que quer dizer |
|---|---|
| 0,0598 | Sem controlar pelo QI, cada ano de estudo está associado a um salário **6,0%** maior |
| **0,0391** | Comparando homens com o **mesmo QI**, cada ano de estudo vale **3,9%**. Cerca de 35% do "efeito" sumiu. |
| 0,0059 | Com a mesma educação, cada ponto de QI → salário 0,59% maior; 10 pontos → 5,9% |

**"Levar em conta o QI" na fórmula.** A diferença entre as duas regressões é só se o QI entra como variável:

| | Regressão curta | Regressão longa |
|---|---|---|
| Fórmula | log(salário) = β₀ + β₁·educ + u | log(salário) = β₀ + β₁·educ + β₂·QI + u |
| No Python | `lwage ~ educ` | `lwage ~ educ + IQ` |
| Onde está o QI | escondido dentro do u, junto com tudo que não medimos | fora do u, com coeficiente próprio (β₂) |
| β₁ estimado | 0,0598 | 0,0391 |
| Que comparação β₁ faz | pessoas com mais e menos estudo, sejam quais forem os QIs. Como quem estuda mais tem, em média, QI maior, mistura as duas coisas | pessoas com o **mesmo QI** e estudo diferente |

Um exemplo: duas pessoas, com 12 e 16 anos de estudo. Pela regressão curta, a segunda ganha cerca de 4 × 6,0% = **24%** a mais, mas parte disso vem do QI provavelmente maior. Pela longa, se as duas têm QI 100, a segunda ganha cerca de 4 × 3,9% = **16%** a mais: o ganho atribuído só ao estudo.

Como a conta "mantém o QI igual"? É a Lição 3.2 (parcializar): na regressão longa, o MQO tira da educação a parte prevista pelo QI e usa só o que sobra, ou seja, as diferenças de estudo entre pessoas de QI parecido.

### Lição 4.2: a fórmula do viés

Por que o coeficiente mudou? Porque o QI (1) afeta o salário e (2) anda junto com a educação. O livro mostra que:

$$\tilde\beta_1 = \hat\beta_1 + \hat\beta_2 \cdot \tilde\delta_1$$

coeficiente na regressão curta = coeficiente na longa + (efeito da variável omitida sobre y) × (coeficiente da regressão da variável omitida em x).

```
Regressão auxiliar: IQ = 53,69 + 3,534 educ
Fórmula:  0,0598 = 0,0391 + 0,0059 × 3,534 = 0,0391 + 0,0207 = 0,0598
```

| Número | O que quer dizer |
|---|---|
| 3,534 | Cada ano a mais de estudo anda junto com 3,5 pontos de QI a mais, em média |
| 0,0207 | O **viés**: 0,0059 × 3,534. A regressão curta superestima o retorno da educação em 2,1 pontos percentuais |
| 0,0598 = 0,0598 | A conta fecha exatamente. Não é aproximação: é álgebra do MQO. |

**A tabela de sinais** (Tabela 3.2 do livro) diz a direção do viés sem rodar nada. Basta raciocinar sobre os dois sinais:

| | Omitida anda junto com x (correlação > 0) | Omitida anda contra x (correlação < 0) |
|---|---|---|
| **Omitida aumenta y (β₂ > 0)** | viés para cima | viés para baixo |
| **Omitida diminui y (β₂ < 0)** | viés para baixo | viés para cima |

Aqui: habilidade aumenta o salário (+) e anda junto com a educação (+), então viés **para cima**. Se qualquer um dos dois fosse zero, não haveria viés: omitir uma variável só atrapalha se ela **afeta y e está correlacionada com x**.

### Lição 4.3: simulação, para ver o viés com os próprios olhos

O script cria 1.000 amostras em que o efeito verdadeiro da educação é 0,05 e a habilidade aumenta tanto o salário quanto a educação:

```
Efeito verdadeiro de educ: 0,050
Média das estimativas SEM habilidade (curta): 0,0750   viés: 0,0250
Viés previsto pela fórmula:                    0,0250
Média das estimativas COM habilidade (longa): 0,0499   viés: -0,0001
```

| Número | O que quer dizer |
|---|---|
| 0,0750 | Sem a habilidade, o MQO erra **sempre para cima**. A média de mil amostras não chega perto de 0,05. |
| 0,0250 | O viés é metade do efeito verdadeiro, exatamente o que a fórmula previa |
| 0,0499 | Com a habilidade no modelo, o viés desaparece |

![Viés de variável omitida](resultados/fig3_vies_variavel_omitida.png)

Compare com a Lição 2.7: lá, as estimativas se espalhavam *em volta* do valor verdadeiro. Aqui, a nuvem azul inteira está deslocada. **Mais dados não resolvem viés**: com amostras maiores, a nuvem azul fica mais estreita, mas continua em 0,075. Para resolver é preciso medir a variável omitida, ou usar outra estratégia, como variáveis instrumentais (capítulo 15).

**E o contrário?** O script também inclui uma variável **irrelevante**, que anda junto com educ mas não afeta o salário:

```
  média das estimativas: 0,0503   desvio-padrão: 0,0179
  sem a irrelevante:     0,0499   desvio-padrão: 0,0094
```

A média continua em 0,05: **sem viés**. Mas o desvio-padrão quase dobra: **mais imprecisão**. Resumo da seção 3.3 e 3.4 do livro:

| Erro de especificação | Viés? | Precisão? |
|---|---|---|
| Omitir variável relevante correlacionada com x | **Sim** | — |
| Incluir variável irrelevante | Não | Pior, se ela for correlacionada com x |

---

## 5. As hipóteses, em uma página

Os resultados "o MQO é não viesado" e "o erro-padrão é este" não valem sempre. Valem sob hipóteses, que o livro numera assim:

| Hipótese | Regressão simples | Regressão múltipla | Em palavras | Se falhar |
|---|---|---|---|---|
| 1 | RLS.1 | RLM.1 | O modelo é linear nos parâmetros (y = β₀ + β₁x₁ + ... + u). Pode ter log, quadrado etc. nas variáveis. | O modelo está mal escrito |
| 2 | RLS.2 | RLM.2 | Amostra aleatória da população | A amostra pode não representar a população |
| 3 | RLS.3 | RLM.3 | x varia na amostra; na múltipla, nenhuma variável é combinação exata das outras | Não dá para calcular (Lição 3.5) |
| 4 | RLS.4 | RLM.4 | **Média condicional zero**: E(u \| x) = 0. O que está no erro não tem relação com as variáveis explicativas. | **Viés** (seção 4) |
| 5 | RLS.5 | RLM.5 | **Homoscedasticidade**: a variância do erro é a mesma para todo valor de x | Erros-padrão errados (capítulo 8) |

- Com as hipóteses 1 a 4, o MQO é **não viesado** (Lições 2.7 e 4.3).
- Com as hipóteses 1 a 5 (as **hipóteses de Gauss-Markov**), o MQO é o **melhor estimador linear não viesado** (teorema de Gauss-Markov, seção 3.5): nenhum outro estimador linear não viesado tem variância menor.

A hipótese 4 é a que mais importa na prática e a que nunca pode ser testada diretamente, porque u não é observado. Ela é discutida com argumentos: "o que mais poderia afetar y e andar junto com x?".

---

## 6. Exercícios

Os exercícios 1 a 5 são exercícios em computador do livro (numeração da 7ª edição; se algum não bater com o seu exemplar, avise). Os enunciados abaixo seguem os do livro, com palavras próprias. Tente resolver sozinho, em Python, antes de rodar `python codigo/04_exercicios_gabarito.py`. As respostas resumidas estão abaixo de cada exercício, escondidas.

Para carregar uma base: `import wooldridge; d = wooldridge.data("401k")`. Para ver a descrição das variáveis: `wooldridge.data("401k", description=True)`.

### Exercício 1 (cap. 2, C1). Base 401K

Planos de previdência 401(k) são planos de aposentadoria oferecidos por empresas americanas. `prate` é a porcentagem dos funcionários que aderem ao plano; `mrate` é quanto a empresa deposita para cada dólar que o funcionário poupa (mrate = 0,5: a empresa coloca 50 centavos por dólar).

(a) Calcule as médias de prate e mrate. (b) Estime prate = β₀ + β₁ mrate + u e interprete o intercepto e a inclinação. (c) Preveja prate para mrate = 3,5. A previsão é razoável? (d) Quanto da variação de prate a contrapartida explica?

<details><summary>Resposta</summary>

(a) 87,36% e 0,732. (b) prate = 83,08 + 5,86 mrate. Sem contrapartida, adesão prevista de 83,1%; cada dólar de contrapartida por dólar poupado → +5,9 pontos percentuais de adesão. (c) 103,6%, impossível: a reta não sabe que há um teto de 100% e mrate = 3,5 está muito além da maioria dos dados. (d) R² = 0,075: 7,5%.
</details>

### Exercício 2 (cap. 2, C3). Base SLEEP75

`sleep` é o total de minutos dormidos por semana e `totwrk` o total de minutos trabalhados por semana.

(a) Estime sleep = β₀ + β₁ totwrk + u e interprete o intercepto, em horas por noite. (b) Se alguém trabalha 2 horas a mais por semana, quanto o sono muda? O efeito é grande?

<details><summary>Resposta</summary>

(a) sleep = 3.586,4 − 0,151 totwrk. Quem não trabalha dorme, previsto, 3.586 min/semana ≈ 8,5 h por noite. (b) −0,151 × 120 = −18 minutos por semana, cerca de 2,6 minutos por noite: um efeito pequeno. Cada hora de trabalho a mais "tira" uns 9 minutos de sono.
</details>

### Exercício 3 (cap. 2, C4). Base WAGE2

`wage` é o salário mensal em dólares e `IQ` o QI.

(a) Calcule o salário médio e o QI médio e seu desvio-padrão. (b) Estime wage em IQ. Quanto muda o salário se o QI aumenta 15 pontos? O QI explica muito da variação dos salários? (c) Estime log(wage) em IQ. Quanto muda o salário, em %, com 15 pontos a mais de QI?

<details><summary>Resposta</summary>

(a) US$ 957,95; QI médio 101,3 com DP de 15,05. (b) wage = 116,99 + 8,30 IQ: 15 pontos → +US$ 124,55 por mês. R² = 0,096: menos de 10%. (c) Coeficiente 0,0088: 0,88% por ponto, cerca de 13,2% para 15 pontos.
</details>

### Exercício 4 (cap. 3, C1). Base BWGHT

`bwght` é o peso ao nascer, em onças (1 onça ≈ 28,35 g); `cigs` é o número médio de cigarros por dia que a mãe fumou na gravidez; `faminc` é a renda familiar anual, em mil dólares.

(a) Antes de estimar: qual o sinal provável do efeito de faminc no peso? Você espera correlação positiva ou negativa entre cigs e faminc? (b) Estime bwght em cigs, e depois em cigs e faminc. Interprete o coeficiente de cigs em gramas. O efeito do cigarro muda muito ao incluir a renda? Isso bate com o viés previsto em (a)?

<details><summary>Resposta</summary>

(a) Renda deve aumentar o peso (mais acesso a saúde e alimentação). Famílias mais ricas tendem a fumar menos: correlação negativa (é −0,173). Positivo × negativo → omitir a renda gera viés **negativo**, deixando o efeito do cigarro mais negativo do que deveria. (b) Curta: −0,514; longa: −0,463 (e +0,093 para faminc). Com a mesma renda, cada cigarro por dia → 0,46 onça ≈ 13 g a menos; um maço por dia → cerca de 263 g. A mudança ao incluir a renda é pequena e na direção prevista. Os R² (0,023 e 0,030) são baixíssimos, o que não invalida a estimativa.
</details>

### Exercício 5 (cap. 3, C2). Base HPRICE1

`price` é o preço da casa em mil dólares; `sqrft` a área em pés quadrados (1 pé² ≈ 0,093 m²); `bdrms` o número de quartos.

(a) Estime price em sqrft e bdrms. (b) Qual o aumento de preço de um quarto a mais, mantendo a área? (c) E de um quarto a mais com 140 pés² de área a mais? Compare com (b). (d) Que fração da variação dos preços o modelo explica? (e) A primeira casa foi vendida por 300 mil. Qual o preço previsto? O comprador pagou caro ou barato?

<details><summary>Resposta</summary>

(a) price = −19,31 + 0,128 sqrft + 15,20 bdrms. (b) US$ 15.198. (c) 15,20 + 140 × 0,128 = 33,18 mil: mais que o dobro, porque agora a área também aumenta. (d) R² = 0,632: 63%. (e) Previsto: 354,6 mil; resíduo −54,6 mil: pagou uns US$ 54.600 a menos que o previsto, barato pela régua do modelo (que ignora localização, conservação etc.).
</details>

### Exercício 6 (extra, seção 3.2). Parcializar à mão

Na base WAGE1, regrida educ em exper e tenure e guarde o resíduo. Regrida log(wage) nesse resíduo. Compare a inclinação com o coeficiente de educ na regressão de log(wage) em educ, exper e tenure. Explique por que são iguais.

<details><summary>Resposta</summary>

Ambos dão 0,092029. O resíduo é a parte da educação que não é explicada por exper e tenure; a regressão múltipla usa exatamente essa parte (teorema de Frisch-Waugh-Lovell).
</details>

### Exercício 7 (extra, seção 2.4 e Exemplo 2.3). Unidades, base CEOSAL1

`salary` é o salário anual do presidente da empresa em **mil** dólares; `roe` é o retorno sobre o patrimônio, em %.

(a) Estime salary em roe e interprete a inclinação em dólares. (b) Crie o salário em dólares (× 1000) e o roe em decimal (÷ 100) e estime de novo. Explique a mudança dos coeficientes. (c) O R² mudou?

<details><summary>Resposta</summary>

(a) salary = 963,19 + 18,50 roe: 1 ponto percentual de roe a mais → US$ 18.501 a mais por ano. (b) Intercepto 963.191 e inclinação 1.850.119: y × 1000 multiplica os dois coeficientes por 1000; x ÷ 100 multiplica a inclinação por 100. Um aumento de 0,01 no roe decimal (= 1 ponto percentual) → US$ 18.501, a mesma resposta. (c) Não: 0,0132 nos dois. E é baixíssimo: a rentabilidade explica só 1,3% da variação.
</details>

### Perguntas para pensar (sem código)

1. Numa regressão de nota em horas de estudo, qual variável omitida pode causar viés? Em que direção?
2. Uma regressão de vendas de sorvete em afogamentos tem coeficiente positivo e R² alto. Proibir sorvete reduz afogamentos? Use a fórmula do viés para explicar.
3. Por que adicionar variáveis ao modelo nunca reduz o R², mas pode piorar o erro-padrão de um coeficiente?

<details><summary>Respostas</summary>

1. Habilidade ou motivação, por exemplo. Se alunos mais motivados estudam mais (+) e motivação aumenta a nota (+), o viés é para cima: o efeito das horas parece maior do que é. Mas se alunos com mais dificuldade estudam mais (−), o viés vai para baixo. Raciocinar sobre o sinal é o exercício.
2. Não. A temperatura afeta os dois (+ nos afogamentos, + nas vendas): a variável omitida explica toda a associação. R² alto não diz nada sobre causalidade.
3. O R² mede só o ajuste nesta amostra. O erro-padrão de βⱼ depende de 1 − R²ⱼ: uma variável nova correlacionada com xⱼ aumenta R²ⱼ e, com isso, a variância de β̂ⱼ (Lição 3.5 e o final da Lição 4.3).
</details>

---

## 7. Onde isso aparece no artigo de Botelho, Madeira e Rangel

O projeto final do laboratório é a replicação de [Botelho, Madeira e Rangel (2015)](../../artigos/botelho-madeira-rangel-2015-discriminacao-notas/GUIA.md), que pergunta se professores dão notas menores a alunos negros. Com os capítulos 2 e 3, você já entende o primeiro passo do artigo:

- **Regressão com dummy (cap. 2).** A regressão da nota numa variável que vale 1 para negros e 0 para brancos dá a diferença bruta de notas: −0,338 desvio-padrão, cerca de 0,57 ponto na escala de 0 a 10.
- **Viés de variável omitida (cap. 3).** Essa diferença bruta mistura discriminação com diferença de aprendizado. A variável omitida é "o quanto o aluno sabe". Ela afeta a nota (+) e, nos dados, é em média menor entre alunos negros (correlação negativa com a dummy). Positivo × negativo: omitir o aprendizado gera viés **negativo**, exagerando a discriminação.
- **Regressão múltipla como solução (cap. 3).** O artigo controla pela nota numa prova cega (corrigida sem saber a raça do aluno). Com isso, a diferença cai para algo entre −0,094 e −0,040 DP na Tabela 1, conforme os controles. É a mesma lógica da Lição 4.1, em que o retorno da educação caiu ao controlar pelo QI.

O resto do artigo (efeitos fixos, erro de medida, variáveis instrumentais) usa os capítulos seguintes da trilha.

---

## 8. Glossário

| Termo em português | Em inglês | Significado |
|---|---|---|
| Variável dependente | dependent variable | A variável que queremos explicar (y) |
| Variável explicativa / independente | explanatory / independent variable | A variável usada para explicar y (x) |
| Erro | error term, disturbance | Tudo que afeta y e não está no modelo (u). Nunca observado. |
| Resíduo | residual | Valor real menos valor previsto (û). Calculado a partir dos dados. |
| Intercepto | intercept | Valor previsto de y quando todos os x valem zero (β₀) |
| Inclinação, coeficiente | slope, coefficient | Mudança em y quando x aumenta uma unidade (β₁) |
| MQO | OLS, ordinary least squares | Método que escolhe os β que minimizam a soma dos resíduos ao quadrado |
| Valor previsto, valor ajustado | fitted value | ŷ, o y que a reta prevê |
| SQT, SQE, SQR | SST, SSE, SSR | Somas dos quadrados total, explicada e dos resíduos |
| R², coeficiente de determinação | R-squared | Fração da variação de y explicada pelo modelo |
| R² ajustado | adjusted R-squared | R² com desconto pelo número de variáveis |
| Elasticidade | elasticity | Variação percentual de y quando x sobe 1% |
| Não viesado | unbiased | Em média, sobre muitas amostras, acerta o valor verdadeiro |
| Viés | bias | Diferença sistemática entre a média das estimativas e o valor verdadeiro |
| Viés de variável omitida | omitted variable bias | Viés por deixar de fora uma variável que afeta y e é correlacionada com x |
| *Ceteris paribus* | *ceteris paribus* | "Tudo o mais constante" |
| Parcializar | partialling out | Retirar de uma variável a parte explicada pelas outras |
| Multicolinearidade | multicollinearity | Correlação alta entre variáveis explicativas |
| FIV, fator de inflação da variância | VIF, variance inflation factor | 1/(1 − R²ⱼ): quanto a correlação com as outras variáveis aumenta a variância de β̂ⱼ |
| Homoscedasticidade | homoskedasticity | Variância do erro igual para todos os valores de x |
| Erro-padrão | standard error | Estimativa de quanto o coeficiente varia de amostra para amostra |
| Erro-padrão da regressão | standard error of the regression, SER | σ̂: tamanho típico do resíduo |
| Graus de liberdade | degrees of freedom | n − k − 1: observações menos parâmetros estimados |
| Melhor estimador linear não viesado | BLUE | O que o MQO é sob as hipóteses de Gauss-Markov |

---

## 9. Mapa: guia × livro

| Lição do guia | Seção do livro | Exemplo ou exercício do livro |
|---|---|---|
| 2.1, 2.2 | 2.1 e 2.2 | Exemplo 2.4 (WAGE1) |
| 2.3 | 2.3 | Propriedades algébricas do MQO; o livro faz o mesmo com CEOSAL1 |
| 2.4 | 2.3 | Grau de ajuste (R²); o livro calcula o R² de CEOSAL1 e VOTE1 |
| 2.5, exercício 7 | 2.4 | Exemplo 2.3 (CEOSAL1) |
| 2.6 | 2.4 | Exemplos 2.10 e 2.11; Tabela 2.3 |
| 2.7, 2.8 | 2.5 | Teorema 2.1 (não viés), Teorema 2.2 (variância) |
| 3.1 | 3.1 e 3.2 | Exemplo 3.1 (GPA1) |
| 3.2, exercício 6 | 3.2 | Interpretação de "parcializar" |
| 3.3 | 3.2 | Exemplo 3.2 (WAGE1) |
| 3.4 | 3.2 | Grau de ajuste |
| 3.5, 3.6 | 3.4 | Variância dos estimadores de MQO, multicolinearidade |
| 4.1 a 4.3 | 3.3 | Viés de variável omitida; Tabela 3.2. O QI como medida de habilidade volta no capítulo 9 (variáveis *proxy*). |
| Seção 5 | 2.5, 3.3, 3.5 | Hipóteses RLS.1 a RLS.5, RLM.1 a RLM.5, Teorema de Gauss-Markov |
| Exercícios 1 a 3 | Cap. 2 | Exercícios em computador C1, C3, C4 |
| Exercícios 4 e 5 | Cap. 3 | Exercícios em computador C1, C2 |

**Próximo passo da trilha:** [capítulo 4](../cap04-inferencia/GUIA.md) (inferência: testes t e F, intervalos de confiança), que transforma a regra prática "coeficiente ± 2 erros-padrão" em testes formais.
