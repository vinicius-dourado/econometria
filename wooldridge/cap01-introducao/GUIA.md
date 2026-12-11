# Guia de estudo: a natureza da econometria e dos dados econômicos (Wooldridge, capítulo 1)

Este é o ponto de partida da trilha do laboratório. Ele cobre o capítulo 1 de *Introdução à Econometria: Uma Abordagem Moderna*, de Jeffrey Wooldridge (7ª edição, tradução da Cengage), e usa as bases de dados do próprio livro. Não é preciso saber nada de econometria, nem de estatística, para começar: todo termo é explicado na primeira vez que aparece e todo número vem com o que ele quer dizer.

O capítulo 1 não tem nenhuma regressão. Ele responde a três perguntas que vêm antes de qualquer conta: **o que a econometria tenta fazer**, **que tipos de dados ela usa** e **por que "andar junto" não é o mesmo que "causar"**. Por isso as lições abaixo usam só contagens, médias e correlações. Se você já leu o [guia dos capítulos 2 e 3](../cap02-03-regressao/GUIA.md), este guia explica de onde vêm as perguntas que ele responde.

**Como usar.** Leia o capítulo do livro e este guia lado a lado. Cada lição mostra a saída de um script e explica cada número. Rode os scripts e confira:

```bash
pip install -r requirements.txt   # na raiz do repositório
cd wooldridge/cap01-introducao
python codigo/01_tipos_de_dados.py               # seção 1.3: os quatro tipos de dados
python codigo/02_causalidade_ceteris_paribus.py  # seção 1.4: causalidade e ceteris paribus
python codigo/03_exercicios_gabarito.py          # gabarito dos exercícios (rode depois de tentar!)
```

Nos scripts, cada resultado vem seguido de linhas que começam com `->`. Elas dizem, em português, o que o número significa. A saída completa de tudo está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Sumário

1. [Antes de começar: vocabulário mínimo](#1-antes-de-começar-vocabulário-mínimo)
2. [O que é econometria (seções 1.1 e 1.2)](#2-o-que-é-econometria-seções-11-e-12)
3. [A estrutura dos dados econômicos (seção 1.3)](#3-a-estrutura-dos-dados-econômicos-seção-13)
4. [Causalidade e ceteris paribus (seção 1.4)](#4-causalidade-e-ceteris-paribus-seção-14)
5. [Quatro perguntas para qualquer estudo](#5-quatro-perguntas-para-qualquer-estudo)
6. [Exercícios](#6-exercícios)
7. [Onde isso aparece no artigo de Botelho, Madeira e Rangel](#7-onde-isso-aparece-no-artigo-de-botelho-madeira-e-rangel)
8. [Glossário](#8-glossário)
9. [Mapa: guia × livro](#9-mapa-guia--livro)

---

## 1. Antes de começar: vocabulário mínimo

**Base de dados.** Uma tabela. Cada linha é uma **observação** (uma pessoa, uma empresa, uma cidade, um ano) e cada coluna é uma **variável** (salário, anos de estudo, taxa de desemprego...). O número de linhas se chama **n**, o tamanho da amostra.

**População e amostra.** A **população** é o grupo inteiro sobre o qual queremos aprender (todos os trabalhadores dos EUA). A **amostra** é a parte dela que temos nos dados (526 trabalhadores). A econometria usa a amostra para aprender sobre a população.

**Média.** Soma dos valores dividida por n. Se cinco pessoas ganham 2, 3, 4, 5 e 6, a média é 4.

**Mediana.** O valor do meio quando os dados são ordenados. Para 2, 3, 4, 5 e 100, a mediana é 4 e a média é 22,8: a mediana não se deixa levar por valores extremos.

**Desvio-padrão (DP).** O quanto os valores costumam se afastar da média. Salários 5, 6, 6, 6, 7 têm DP pequeno (todos perto de 6); salários 2, 4, 6, 8, 10 têm DP grande.

**Variável binária (dummy).** Uma variável que só vale 0 ou 1: `female` = 1 se a pessoa é mulher, 0 se é homem. A **média de uma dummy é a proporção de 1s**: se a média de `female` é 0,479, então 47,9% da amostra são mulheres.

**Correlação.** Um número entre −1 e 1 que diz se duas variáveis andam juntas. Positiva: quando uma é alta, a outra tende a ser alta. Negativa: quando uma é alta, a outra tende a ser baixa. Perto de zero: não há relação em linha reta. **A correlação não diz qual variável afeta qual, nem se alguma afeta a outra.** Esse é o assunto da seção 4.

**Logaritmo (log).** Neste livro, log é sempre o logaritmo natural. O que importa saber agora: **uma diferença de 0,01 no log é, aproximadamente, uma diferença de 1%** no valor original. O exercício 3 mostra isso com números.

---

## 2. O que é econometria (seções 1.1 e 1.2)

### A ideia

A **econometria** usa métodos estatísticos para responder perguntas econômicas com dados: testar teorias, medir relações entre variáveis, avaliar políticas públicas e fazer previsões. Exemplos de perguntas: um programa de treinamento aumenta o salário de quem participa? Mais policiais reduzem o crime? Quanto rende, em salário, um ano a mais de estudo?

O que separa a econometria da estatística em geral é o tipo de dado. Na física ou na medicina, muitas vezes dá para fazer um **experimento**: o pesquisador decide quem recebe o tratamento. Na economia, quase sempre temos **dados não experimentais** (ou **observacionais**): olhamos o que as pessoas, empresas e governos escolheram fazer. Não podemos sortear quem vai para a faculdade. Grande parte do livro trata de como tirar conclusões confiáveis mesmo assim.

### Os passos de uma análise empírica (seção 1.2)

Uma **análise empírica** é um estudo que usa dados para testar uma teoria ou medir uma relação. O livro descreve os passos:

1. **Formular a pergunta.** Por exemplo: o treinamento profissional aumenta a produtividade do trabalhador?
2. **Escrever um modelo econômico.** Uma relação entre variáveis, vinda da teoria ou do bom senso. No **Exemplo 1.2** (treinamento e produtividade), o salário depende da escolaridade, da experiência e do treinamento:

   $$\text{salário} = f(\text{educ}, \text{exper}, \text{treino})$$

   No **Exemplo 1.1** (modelo econômico do crime, de Gary Becker), as horas dedicadas ao crime dependem do salário no trabalho legal, de outras rendas, da probabilidade de ser preso, da probabilidade de ser condenado, da pena esperada e da idade.

3. **Transformar em um modelo econométrico.** O modelo econômico não diz a forma de f nem trata do que não conseguimos medir. O modelo econométrico escolhe uma forma (em geral, uma soma) e acrescenta um termo para o resto:

   $$\text{salário} = \beta_0 + \beta_1\,\text{educ} + \beta_2\,\text{exper} + \beta_3\,\text{treino} + u$$

   - Os **β** (beta) são os **parâmetros**: números desconhecidos que queremos estimar. **β₃** é o que interessa aqui: quanto o salário muda com o treinamento, mantendo educação e experiência iguais.
   - **u** é o **termo de erro**: tudo que afeta o salário e não está no modelo (habilidade inata, motivação, sorte, saúde). Ele sempre existe, porque nenhum modelo capta tudo. Lidar com o u é o problema central da econometria.

4. **Formular hipóteses sobre os parâmetros.** "O treinamento não tem efeito" vira **β₃ = 0**. Testar isso com dados é o assunto do capítulo 4.
5. **Coletar dados, estimar e testar.** É o que o resto do livro ensina, a começar pela regressão do capítulo 2.

| Termo | Exemplo 1.2 | O que é |
|---|---|---|
| Variável que queremos explicar | salário | O resultado que nos interessa |
| Variáveis explicativas | educ, exper, treino | O que, pela teoria, afeta o resultado |
| Parâmetro de interesse | β₃ | O efeito do treinamento, com educ e exper iguais |
| Erro (u) | habilidade, motivação... | O que afeta o salário e ficou de fora |
| Hipótese a testar | β₃ = 0 | "O treinamento não muda o salário" |

---

## 3. A estrutura dos dados econômicos (seção 1.3)

Antes de qualquer conta, descubra que **tipo** de base você tem. O tipo decide quais métodos servem. O livro separa quatro tipos, e o script [`codigo/01_tipos_de_dados.py`](codigo/01_tipos_de_dados.py) mostra um exemplo real de cada.

### Lição 1.1: corte transversal (base WAGE1, como na Tabela 1.1)

Um **corte transversal** é uma amostra de pessoas, famílias, empresas ou cidades, todas observadas **num mesmo momento**.

```
       wage  educ  exper  female  married
obsno
1      3,10    11      2       1        0
2      3,24    12     22       1        1
3      3,00    11      2       0        0
4      6,00     8     44       0        1
5      5,30    12      7       0        1
6      8,75    16      9       0        1

Linhas (observações): 526   Colunas (variáveis): 24
Média do salário na ordem original: 5,8961  |  com as linhas embaralhadas: 5,8961
Proporção de mulheres: 47,9%   Proporção de casados: 60,8%
```

| Número | O que quer dizer |
|---|---|
| Linha 1: 3,10; 11; 2; 1; 0 | Uma mulher (female = 1), solteira (married = 0), com 11 anos de estudo e 2 de experiência, que ganha **US$ 3,10 por hora**, em dólares de 1976 |
| Linha 4: 6,00; 8; 44; 0; 1 | Um homem casado, com 8 anos de estudo e 44 de experiência, que ganha US$ 6,00 por hora |
| 526 | Trabalhadores americanos entrevistados em 1976 (n = 526) |
| 24 | Características guardadas sobre cada um; a tabela mostra só 5 |
| 5,8961 = 5,8961 | Embaralhar as linhas não muda a média. **Num corte transversal, a ordem das linhas não carrega informação.** |
| 47,9% | Média da dummy `female`: quase metade da amostra são mulheres |
| 60,8% | Média da dummy `married`: 61% são casados |

O que importa num corte transversal é como as pessoas foram escolhidas. O ideal é a **amostragem aleatória**: cada pessoa da população teve a mesma chance de ser sorteada. Isso vira uma hipótese formal no capítulo 2 (RLS.2). Quando falha (por exemplo, se só entrevistamos quem tem telefone fixo), a amostra pode não representar a população.

### Lição 1.2: série temporal (base PRMINWGE, como na Tabela 1.3)

Uma **série temporal** acompanha **uma mesma unidade** (um país, uma empresa) ao longo do tempo, com uma observação por período.

```
       year  avgmin  avgcov  prunemp    prgnp
obsno
1      1950    0,20    0,20    15,40   878,70
2      1951    0,21    0,21    16,00   925,00
...
Anos: de 1950 a 1987, 38 observações (uma por ano)
Correlação entre o desemprego de um ano e o do ano anterior: 0,91
```

| Número | O que quer dizer |
|---|---|
| 1950 a 1987, 38 | Cada linha é **um ano** de Porto Rico. São 38 anos, logo 38 observações |
| avgmin = 0,20 (1950) | Salário mínimo médio de US$ 0,198 por hora |
| avgcov = 0,20 (1950) | 20% dos trabalhadores estavam cobertos pela lei do salário mínimo |
| prunemp = 15,40 | Taxa de desemprego de 15,4% |
| prgnp = 878,70 | PNB (produto nacional bruto) de Porto Rico, em milhões de dólares |
| **0,91** | O desemprego de um ano é quase igual ao do ano anterior. Numa série temporal, as observações **não são independentes** e **a ordem das linhas importa**: embaralhar os anos destruiria a série. |

Esse "lembrar do passado" é o que torna séries temporais mais difíceis. Elas têm capítulos próprios no livro (10 a 12). Outra característica: a **frequência** dos dados (anual, trimestral, mensal, diária).

![Série temporal de Porto Rico](resultados/fig1_serie_temporal_porto_rico.png)

```
Correlação entre cobertura do mínimo e desemprego, 1950-1987: 0,59
  1950 -> 1970: cobertura 0,20 -> 0,46, desemprego 15,4% -> 10,7%
  1970 -> 1982: cobertura 0,46 -> 0,58, desemprego 10,7% -> 22,8%
```

| Número | O que quer dizer |
|---|---|
| **0,59** | No período todo, anos com mais cobertura do mínimo tiveram mais desemprego. Parece que o mínimo gera desemprego. |
| 0,20 → 0,46 e 15,4% → 10,7% | Mas de 1950 a 1970 a cobertura **mais que dobrou** e o desemprego **caiu** quase 5 pontos percentuais |
| 0,46 → 0,58 e 10,7% → 22,8% | A correlação positiva vem quase toda dos anos 1970 e 1980, quando choques do petróleo e recessões atingiram toda a economia |

**Ponto percentual × por cento.** O desemprego caiu de 15,4% para 10,7%: uma queda de **4,7 pontos percentuais** (15,4 − 10,7), que é uma queda de **31%** (4,7 ÷ 15,4). Os dois aparecem o tempo todo; repare em qual está sendo usado.

A lição para o resto do curso: uma correlação calculada sobre uma série inteira pode refletir outros acontecimentos da época, não o efeito da política. O **Exemplo 1.6** do livro (efeito do salário mínimo sobre o desemprego) pergunta exatamente isso, e o capítulo 10 volta a esta base com regressões que controlam por esses fatores.

### Lição 1.3: cortes transversais agrupados (base HPRICE3)

**Cortes transversais agrupados** (*pooled cross sections*) juntam dois ou mais cortes transversais de **anos diferentes**, com **unidades diferentes** em cada ano. O livro mostra um exemplo na Tabela 1.4 (preços de casas); aqui usamos a HPRICE3, uma base parecida.

```
      casas vendidas  preço médio (US$)
year
1978             179          76.628,04
1981             142         120.647,13
```

| Número | O que quer dizer |
|---|---|
| 179 e 142 | Casas vendidas em cada ano numa cidade de Massachusetts. São **casas diferentes**: não acompanhamos a mesma casa |
| 76.628 e 120.647 | Preço médio de venda, em dólares, em cada ano |
| 57% | Alta do preço médio entre 1978 e 1981 (120.647 ÷ 76.628 − 1) |

Os números de casas diferem entre os anos porque são sorteios independentes. Juntar os anos aumenta a amostra e permite ver **como algo mudou** entre os períodos. O livro usa esta base no capítulo 13 para medir quanto um incinerador de lixo, cuja construção começou a ser comentada depois de 1978, derrubou o preço das casas vizinhas. Para isso, a coluna `year` é indispensável: sem ela, misturaríamos casas de épocas com preços diferentes.

### Lição 1.4: dados em painel (bases WAGEPAN e CRIME2)

Em **dados em painel** (ou **longitudinais**), **as mesmas unidades** são observadas em vários períodos.

```
    nr  year  lwage  educ  exper  union
1   13  1980   1,20    14      1      0
2   13  1981   1,85    14      2      1
3   13  1982   1,34    14      3      0
...
8   13  1987   1,67    14      8      0
9   17  1980   1,68    13      4      0
Pessoas diferentes: 545   Anos: 1980 a 1987 (8 anos)   Linhas: 4360 = 545 x 8
```

| Número | O que quer dizer |
|---|---|
| nr = 13, linhas 1 a 8 | A **mesma pessoa** em 8 anos seguidos. `nr` é o código que a identifica |
| educ = 14 em todas | A escolaridade dela não muda no período: é uma característica **fixa** |
| exper = 1, 2, ..., 8 | A experiência sobe 1 por ano, como esperado |
| union = 1 só em 1981 | Ela foi sindicalizada só naquele ano: uma característica que **muda** |
| lwage | Log do salário por hora. Lembre: diferenças de log ≈ variações percentuais |
| 545 × 8 = 4.360 | 545 homens, 8 anos cada: um **painel balanceado** (todos aparecem em todos os anos) |

A grande vantagem do painel: dá para comparar a pessoa **com ela mesma**. O que muda no salário da pessoa 13 quando ela entra no sindicato? Tudo que é fixo nela (habilidade, origem familiar) fica automaticamente constante. Essa ideia é a base dos **efeitos fixos**, nos capítulos 13 e 14.

A base CRIME2 (usada no Exemplo 1.5, com a mesma estrutura da Tabela 1.5 do livro) é outro painel: 46 cidades americanas, cada uma em 1982 e 1987, num total de 92 linhas. Ela não tem coluna de código da cidade: as linhas 0 e 1 são a mesma cidade, as linhas 2 e 3 a seguinte, e assim por diante. Ordenar por unidade e, dentro dela, por ano é a convenção.

**Painel × cortes agrupados.** Os dois têm vários anos. A diferença é se as **mesmas** unidades se repetem (painel) ou se são **outras** a cada ano (cortes agrupados).

### Lição 1.5: como descobrir o tipo de uma base

```
WAGE1      linhas   526   tempo: None   id: None  -> corte transversal (sem coluna de tempo)
PRMINWGE   linhas    38   tempo: year   id: None  -> série temporal (um valor por período)
HPRICE3    linhas   321   tempo: year   id: None  -> cortes agrupados ou painel: veja se há como identificar a unidade
WAGEPAN    linhas  4360   tempo: year   id: nr    -> painel (a mesma unidade em vários períodos)
```

Duas perguntas resolvem quase sempre:

| Há coluna de tempo? | A mesma unidade aparece mais de uma vez? | Tipo |
|---|---|---|
| Não | Não | Corte transversal |
| Sim, um valor por período | (é uma única unidade) | Série temporal |
| Sim, vários por período | Não: unidades diferentes a cada período | Cortes transversais agrupados |
| Sim, vários por período | Sim | Painel |

A HPRICE3 cai no caso ambíguo porque não tem código da casa: só a documentação diz que são vendas diferentes em cada ano. **Sempre leia a descrição da base**: `wooldridge.data("hprice3", description=True)`.

---

## 4. Causalidade e ceteris paribus (seção 1.4)

### A ideia

Quase toda pergunta econômica importante é **causal**: se mudarmos x, o que acontece com y? Mas os dados só mostram **associações**: x e y andam juntos ou não. A ponte entre as duas coisas é a expressão latina ***ceteris paribus***, "**tudo o mais constante**". Medir o efeito causal de x sobre y é medir quanto y muda quando x muda **e nada mais muda**.

Com dados observacionais, quase nunca "tudo o mais" está constante. Três problemas aparecem nas lições abaixo:

| Problema | O que acontece | Lição |
|---|---|---|
| **Causalidade reversa** | y também afeta x (o crime atrai policiais) | 2.1 |
| **Fatores confundidores** | Algo afeta x e y ao mesmo tempo (a habilidade afeta o estudo e o salário) | 2.2, 2.4, 2.5 |
| **Grupos não comparáveis** | Quem recebeu a política já era diferente antes | 2.4 |

Os três têm a mesma raiz: comparamos unidades que diferem em mais coisas do que a variável que nos interessa.

### Lição 2.1: mais polícia, mais crime? (base CRIME2, Exemplo 1.5)

```
Cidades em 1987: 46
Crimes por mil habitantes: média 103,9   Policiais por mil habitantes: média 2,28
Correlação entre policiais por habitante e crimes por habitante: 0,37
Crimes por mil hab. nas 23 cidades com MAIS policiais: 112,8   nas 23 com MENOS: 94,9
```

| Número | O que quer dizer |
|---|---|
| 103,9 | Em média, 104 crimes registrados por mil habitantes em 1987 (cerca de 1 para cada 10 pessoas) |
| 2,28 | Em média, 2,3 policiais para cada mil habitantes |
| **0,37** | Correlação positiva: cidades com mais policiais por habitante têm mais crimes por habitante |
| 112,8 contra 94,9 | Dividindo as cidades ao meio pelo número de policiais, a metade com mais policiais tem uns 18 crimes a mais por mil habitantes |

Ler isso como "a polícia causa crime" seria um erro. O mais provável é o **caminho inverso**: cidades com muito crime contratam mais policiais. A pergunta causal do Exemplo 1.5 é outra: se uma cidade, escolhida ao acaso, ganhar mais policiais, mantendo tudo o mais igual, o crime cai? A correlação entre cidades não responde a isso. O nome técnico desse problema é **simultaneidade** (capítulo 16).

### Lição 2.2: educação e salário, comparando pessoas parecidas (base WAGE2, Exemplo 1.4)

O **Exemplo 1.4** pergunta quanto um ano a mais de estudo aumenta o salário (o **retorno da educação**). O experimento ideal sortearia quantos anos cada pessoa estuda, o que é impossível. Com dados observacionais:

```
Salário mensal médio, 12 anos de estudo (ensino médio): US$ 863  (n = 393)
Salário mensal médio, 16 anos de estudo (faculdade):     US$ 1.109  (n = 150)
Diferença bruta: US$ 246 por mês

QI médio: 12 anos de estudo 96,4   16 anos de estudo 110,8
```

| Número | O que quer dizer |
|---|---|
| US$ 863 e US$ 1.109 | Salário **mensal** médio, em dólares de 1980, de quem parou no ensino médio e de quem fez faculdade |
| 393 e 150 | Quantas pessoas há em cada grupo |
| **US$ 246** | A **diferença bruta**: quem fez faculdade ganha, em média, 246 dólares a mais por mês |
| 96,4 e 110,8 | Mas quem fez faculdade tem QI médio 14 pontos maior. Os grupos diferem em habilidade, não só em estudo |

Parte dos US$ 246 pode ser efeito da habilidade, não do diploma. Para chegar mais perto do ceteris paribus, comparamos pessoas **com QI parecido**. O script divide a amostra em quatro faixas de QI, cada uma com um quarto das pessoas:

```
faixa de QI        12 anos   (n)   16 anos   (n)  diferença
QI baixo               793   133     1.024    10        231
QI médio-baixo         861   126       954    20         93
QI médio-alto          958    95     1.166    48        207
QI alto                873    39     1.125    72        253
Média simples das 4 diferenças dentro das faixas: US$ 196   (bruta era US$ 246)
```

| Número | O que quer dizer |
|---|---|
| 231, 93, 207, 253 | Dentro de cada faixa de QI, quanto quem fez faculdade ganha a mais que quem parou no ensino médio |
| 10, 20 (n) | Poucas pessoas de QI baixo fizeram faculdade. Com grupos tão pequenos, a diferença daquela faixa é pouco confiável (o 93 isolado, por exemplo) |
| **US$ 196** | Com o QI mais ou menos constante, a diferença cai de 246 para 196: uns **20% da diferença bruta vinham do QI**, não do estudo |

O que sobra (196) é mais próximo do efeito causal, mas não é garantido: ainda há fatores **não observados** (motivação, contatos da família) que podem diferir entre os grupos. Repare na lógica, que é a de todo o livro: **comparar unidades iguais em tudo menos na variável de interesse**. A regressão múltipla (capítulo 3) faz isso com várias variáveis ao mesmo tempo e sem precisar dividir a amostra em faixas.

### Lição 2.3: um experimento de verdade (base JTRAIN2, Exemplo 1.2)

Nos anos 1970, um programa americano de treinamento profissional para homens de baixa renda **sorteou** quem participaria. Isso é um **experimento aleatório**.

```
Homens no experimento: 445   sorteados para o treinamento: 185   não sorteados: 260
                                      treinados  não treinados
idade (anos)                              25,82          25,05
anos de estudo                            10,35          10,09
proporção de negros                        0,84           0,83
renda em 1975, ANTES (mil US$)             1,53           1,27
renda em 1978, DEPOIS (mil US$)            6,35           4,55
Diferença em 1978: 1,79 mil dólares de 1982
```

| Número | O que quer dizer |
|---|---|
| 185 e 260 | Quantos foram sorteados para o treinamento e quantos ficaram de fora (o **grupo de controle**) |
| 25,8 e 25,1 anos; 10,3 e 10,1 anos de estudo; 84% e 83% negros | **Antes** do programa, os grupos eram muito parecidos. É o que o sorteio garante |
| 1,53 e 1,27 | Renda anual em 1975, antes do programa: US$ 1.530 e US$ 1.270, em dólares de 1982. Os dois grupos eram muito pobres e parecidos |
| 6,35 e 4,55 | Renda em 1978, **depois** do programa |
| **1,79** | Os treinados ganhavam **US$ 1.794 a mais por ano**, 39% a mais que os não treinados (4,55) |

Como o sorteio tornou os grupos iguais em tudo, **até no que não medimos** (motivação, saúde), a única diferença sistemática entre eles é o treinamento. Por isso a diferença de 1978 é uma estimativa do **efeito causal**. O experimento aleatório é a forma mais limpa de garantir o ceteris paribus. Ainda falta saber se US$ 1.794 pode ser fruto do acaso do sorteio; isso exige o teste do capítulo 4.

### Lição 2.4: o mesmo programa, sem sorteio (base JTRAIN3)

E se, em vez do grupo sorteado, comparássemos os treinados com homens comuns de uma pesquisa domiciliar? É o que acontece quando não há experimento.

```
Treinados: 185 (os mesmos de antes)   grupo de comparação: 2490 homens de uma pesquisa domiciliar
                                      treinados  comparação
idade (anos)                              25,82       34,85
anos de estudo                            10,35       12,12
proporção de negros                        0,84        0,25
renda em 1975, ANTES (mil US$)             1,53       19,06
renda em 1978, DEPOIS (mil US$)            6,35       21,55
Diferença em 1978: -15,20 mil dólares de 1982
```

| Número | O que quer dizer |
|---|---|
| 25,8 contra 34,9 anos; 10,3 contra 12,1 anos de estudo; 84% contra 25% negros | Os grupos eram **muito diferentes** antes do programa |
| 1,53 contra 19,06 | Em 1975, o grupo de comparação ganhava mais de 12 vezes o que ganhavam os futuros treinados |
| **−15,20** | Comparando os dois grupos, o treinamento pareceria **reduzir** a renda em US$ 15.205 por ano |

Os treinados são exatamente os mesmos da Lição 2.3. A única coisa que mudou é **com quem comparamos**. O número negativo não mede o treinamento: mede o fato de o programa ter atendido pessoas muito mais pobres. Esse é o problema central do capítulo 1: **sem ceteris paribus, uma diferença de médias mistura o efeito da política com as diferenças que já existiam entre os grupos**.

![Experimento contra dados observacionais](resultados/fig2_experimento_vs_observacional.png)

Na figura, à esquerda (com sorteio), as barras de 1975 têm a mesma altura: os grupos partem do mesmo lugar. À direita (sem sorteio), a barra cinza de 1975 já é enorme antes de qualquer treinamento.

### Lição 2.5: simulação do adubo (Exemplo 1.3)

O **Exemplo 1.3** pergunta qual o efeito do adubo (fertilizante) na colheita de soja. A dificuldade: a qualidade da terra também afeta a colheita. Numa **simulação**, nós mesmos criamos os dados, então sabemos o efeito verdadeiro. O script cria 1.000 lotes de terra em que o adubo aumenta a colheita em exatamente **10 sacas por hectare**, e a qualidade da terra (que não observamos) também aumenta a colheita.

```
(a) adubo decidido por SORTEIO     diferença de colheita   10,7 sacas   diferença de qualidade da terra  0,03
(b) adubo nas terras melhores      diferença de colheita   31,9 sacas   diferença de qualidade da terra  1,45
Efeito verdadeiro do adubo (nós criamos os dados): 10,0 sacas por hectare
```

| Número | O que quer dizer |
|---|---|
| 10,0 | O efeito verdadeiro, que escrevemos na regra que gera os dados |
| (a) 0,03 | Com sorteio, terras adubadas e não adubadas têm a mesma qualidade média (diferença quase zero) |
| (a) **10,7** | E a diferença de colheita fica perto de 10. Não é exatamente 10 por causa do acaso do sorteio |
| (b) 1,45 | Se o agricultor aduba justamente as terras boas, as adubadas são bem melhores (1,45 desvio-padrão de qualidade a mais) |
| (b) **31,9** | A diferença de colheita soma o efeito do adubo (10) e o da terra melhor (cerca de 22). Conclusão errada: o adubo pareceria três vezes mais eficaz do que é |

É assim que o livro descreve o problema: o experimento ideal sortearia a quantidade de adubo em lotes iguais. Sem sorteio, precisamos medir e "manter constante" a qualidade da terra. Quando ela fica no erro u e anda junto com o adubo, temos o que o capítulo 3 chama de **viés de variável omitida**.

---

## 5. Quatro perguntas para qualquer estudo

O capítulo 1 dá um roteiro que vale para qualquer artigo ou relatório que você ler daqui em diante:

1. **Qual é a pergunta causal?** Escreva-a na forma "se x mudar, com o resto constante, quanto muda y?".
2. **Qual é o tipo de dado?** Corte transversal, série temporal, cortes agrupados ou painel? Isso define os métodos possíveis.
3. **Qual seria o experimento ideal?** Quem seria sorteado para quê? Pensar no experimento ideal mostra o que falta nos dados reais.
4. **O que está no "tudo o mais"?** Liste os fatores que afetam y e podem andar junto com x. Eles foram medidos e mantidos constantes? Se não, para que lado distorcem o resultado?

---

## 6. Exercícios

Os exercícios 1 a 6 são os exercícios em computador C1 a C6 do capítulo 1 do livro. A numeração de C1 a C4 foi conferida com a 6ª edição em inglês; a de C5 e C6, e a igualdade com a 7ª edição em português, foram assumidas. Se algum não bater com o seu exemplar, avise. Os enunciados seguem os do livro, com palavras próprias. Tente resolver sozinho, em Python, antes de rodar `python codigo/03_exercicios_gabarito.py`. As respostas resumidas estão abaixo de cada exercício, escondidas.

Para carregar uma base: `import wooldridge; d = wooldridge.data("wage1")`. Para ver a descrição das variáveis: `wooldridge.data("wage1", description=True)`. Os comandos do pandas que você vai usar: `d.educ.mean()`, `.min()`, `.max()`, `.median()`, `.std()`, `d.female.sum()`, `(d.educ == 0).sum()`, `d[d.cigs > 0]` (filtrar linhas) e `d.math4.corr(d.read4)`.

### Exercício 1 (C1). Base WAGE1

(i) Encontre a escolaridade média, a menor e a maior. (ii) Encontre o salário por hora médio. Ele parece alto ou baixo? (iii) Os salários estão em dólares de 1976. Use o índice de preços ao consumidor (IPC) dos EUA para converter: 56,9 em 1976 e 232,957 em 2013 (confira os valores do seu exemplar). Quantas vezes os preços subiram? (iv) Qual o salário médio em dólares de 2013? Agora parece razoável? (v) Quantas mulheres e quantos homens há na amostra?

<details><summary>Resposta</summary>

(i) Média 12,56 anos; mínimo 0; máximo 18. (ii) US$ 5,90 por hora: parece baixíssimo, porque está em dólares de 1976. (iii) 232,957 ÷ 56,9 = 4,09: os preços em 2013 eram 4,1 vezes os de 1976. (iv) 5,90 × 4,09 = US$ 24,14 por hora, um valor plausível. (v) 252 mulheres e 274 homens.
</details>

### Exercício 2 (C2). Base BWGHT

`cigs` é o número médio de cigarros por dia que a mãe fumou na gravidez; `fatheduc` os anos de estudo do pai; `faminc` a renda familiar anual, em mil dólares de 1988.

(i) Quantas mulheres há na amostra e quantas fumaram na gravidez? (ii) Qual o número médio de cigarros por dia? A média é uma boa medida da mulher "típica"? (iii) Entre as que fumaram, qual a média de cigarros por dia? Por que difere de (ii)? (iv) Qual a escolaridade média do pai? Por que a conta usa só 1.192 observações? (v) Qual a renda familiar média e seu desvio-padrão, em dólares?

<details><summary>Resposta</summary>

(i) 1.388 mulheres; 212 fumaram (15,3%). (ii) 2,09 cigarros por dia. Não descreve a típica: 84,7% fumaram zero (a mediana é 0). (iii) 13,67 cigarros por dia. A média de (ii) inclui os zeros das não fumantes. (iv) 13,19 anos. O dado do pai está faltando para 196 mulheres; o pandas ignora os valores faltantes. (v) Média US$ 29.027 e DP US$ 18.739 (faminc × 1000).
</details>

### Exercício 3 (C3). Base MEAP01

Dados de escolas de ensino fundamental de Michigan em 2001. `math4` e `read4` são as porcentagens de alunos do 4º ano com desempenho satisfatório em matemática e leitura; `exppp` é o gasto por aluno, em dólares.

(i) Quais o maior e o menor valor de math4? Fazem sentido? (ii) Quantas escolas têm 100% de aprovação em matemática? Que porcentagem da amostra isso representa? (iii) Quantas têm exatamente 50%? (iv) Compare as médias de math4 e read4. Qual teste é mais difícil? (v) Qual a correlação entre math4 e read4? O que você conclui? (vi) Qual a média e o desvio-padrão de exppp? O gasto varia muito? (vii) A escola A gasta US$ 6.000 por aluno e a B, US$ 5.500. Em quantos por cento A gasta mais que B? Compare com 100 × [log(6.000) − log(5.500)].

<details><summary>Resposta</summary>

(i) 100 e 0. Fazem sentido, porque é uma porcentagem: há escolas em que todos passaram e escolas em que ninguém passou. (ii) 38 escolas, 2,1% de 1.823. (iii) 17. (iv) Matemática 71,9%, leitura 60,1%: leitura é mais difícil de passar. (v) 0,843: escolas boas numa matéria tendem a ser boas na outra. (vi) Média US$ 5.194,87; DP US$ 1.091,89, cerca de 21% da média: há variação, mas moderada. (vii) Exato: 9,09%. Com log: 8,70%. A aproximação é boa para diferenças pequenas e será usada o tempo todo a partir do capítulo 2.
</details>

### Exercício 4 (C4). Base JTRAIN2

`train` = 1 se o homem recebeu treinamento; `re78` é a renda de 1978, em mil dólares de 1982; `unem78` = 1 se ficou desempregado o ano inteiro de 1978.

(i) Que fração recebeu treinamento? (ii) Qual a renda média de 1978 dos treinados e dos não treinados? A diferença é economicamente grande? (iii) Que fração de cada grupo ficou desempregada em 1978? Comente. (iv) O programa parece eficaz? O que tornaria a conclusão mais convincente?

<details><summary>Resposta</summary>

(i) 0,416 (185 de 445). (ii) 6,349 e 4,555 mil: diferença de US$ 1.794 por ano, 39% a mais. Grande. (iii) 24,3% contra 35,4%: 11 pontos percentuais a menos de desemprego entre os treinados. (iv) Parece eficaz. Para convencer mais: conferir que os grupos eram parecidos antes do programa (Lição 2.3), saber como os participantes foram escolhidos (aqui, por sorteio) e verificar se as diferenças não são fruto do acaso (capítulo 4).
</details>

### Exercício 5 (C5). Base FERTIL2

Mulheres de Botsuana em 1988. `children` é o número de filhos vivos; `electric` = 1 se a casa tem eletricidade.

(i) Qual o menor e o maior número de filhos? Qual a média? (ii) Que porcentagem das mulheres tem eletricidade em casa? (iii) Compare o número médio de filhos de quem tem e de quem não tem eletricidade. (iv) Isso mostra que a eletricidade causa menos filhos? Explique.

<details><summary>Resposta</summary>

(i) 0 e 13; média 2,27. (ii) 14,0% (o dado falta para 3 mulheres). (iii) Com eletricidade 1,899; sem 2,328: 0,43 filho a menos. (iv) Não. As mulheres com eletricidade estudaram muito mais (8,8 contra 5,4 anos) e 86% moram em cidades (contra 46%). Estudo e vida urbana reduzem o número de filhos por conta própria. Para chegar ao efeito ceteris paribus seria preciso comparar mulheres iguais nesses fatores.
</details>

### Exercício 6 (C6). Base COUNTYMURDERS

Condados americanos de 1980 a 1996. Use só o ano de 1996. `murders` é o número de homicídios e `execs` o número de execuções (pena de morte).

(i) Quantos condados há? Quantos tiveram zero homicídios? Quantos tiveram ao menos uma execução? Qual o maior número de execuções? (ii) Calcule média e desvio-padrão de murders e execs. Comente. (iii) Qual a correlação entre murders e execs? (iv) Isso mostra que execuções não reduzem homicídios?

<details><summary>Resposta</summary>

(i) 2.197 condados; 1.051 (48%) sem homicídios; 31 com ao menos uma execução; máximo de 3. (ii) Homicídios: média 6,39, DP 39,76; execuções: média 0,016, DP 0,142. O DP muito maior que a média mostra que quase todos os condados têm poucos casos e uns poucos condados grandes têm centenas (o maior, 1.403). (iii) 0,210, positiva. (iv) Não. Como na Lição 2.1, a causalidade pode ir ao contrário (mais homicídios levam a mais condenações à morte), e condados populosos têm mais dos dois só pelo tamanho. Seria preciso comparar condados iguais em tudo menos nas execuções, ou acompanhar o mesmo condado no tempo (painel).
</details>

### Perguntas para pensar (sem código)

1. Classifique: (a) o PIB do Brasil de 1990 a 2024; (b) a PNAD de 2023; (c) a PNAD de 2015 e a de 2023 juntas; (d) as notas dos mesmos alunos no 5º, 7º e 9º ano.
2. Hospitais com mais médicos por leito têm mais mortes por paciente. Proponha uma explicação que não seja "médicos matam pacientes".
3. Uma escola adotou tablets e as notas subiram no ano seguinte. Por que isso não basta para dizer que os tablets aumentaram as notas? Como seria o experimento ideal?
4. Por que um R² alto (capítulo 2) não resolveria nenhum dos problemas da seção 4?

<details><summary>Respostas</summary>

1. (a) Série temporal. (b) Corte transversal. (c) Cortes transversais agrupados: a PNAD sorteia domicílios diferentes a cada edição. (d) Painel.
2. Causalidade reversa e grupos não comparáveis: hospitais que recebem os casos mais graves (centros de referência) precisam de mais médicos e têm mais mortes. A gravidade dos pacientes afeta as duas variáveis.
3. Outras coisas podem ter mudado no mesmo ano (professores novos, prova mais fácil, alunos diferentes). O experimento ideal sortearia quais escolas, ou quais turmas, recebem tablets, e compararia as notas dos dois grupos no mesmo ano.
4. O R² mede o quanto a reta se ajusta aos dados, não se a relação é causal. A correlação entre polícia e crime ou entre adubo e colheita (caso b) pode ter R² alto e estar completamente errada como medida de efeito.
</details>

---

## 7. Onde isso aparece no artigo de Botelho, Madeira e Rangel

O projeto final do laboratório é a replicação de [Botelho, Madeira e Rangel (2015)](../../artigos/botelho-madeira-rangel-2015-discriminacao-notas/GUIA.md), que pergunta se professores dão notas menores a alunos negros. Com o capítulo 1, você já consegue responder às quatro perguntas da seção 5 para o artigo:

1. **Pergunta causal.** Se um aluno fosse negro em vez de branco, **com o mesmo aprendizado e o mesmo comportamento**, a nota que o professor dá mudaria? O "com o mesmo..." é o ceteris paribus.
2. **Tipo de dado.** Um **corte transversal** de 277.444 alunos do 8º ano da rede estadual de São Paulo em 2010, com algumas notas de anos anteriores dos mesmos alunos.
3. **Experimento ideal.** Enviar ao professor provas idênticas, sorteando a raça atribuída ao aluno. Como isso não foi feito, os autores procuram chegar perto comparando alunos com o mesmo desempenho numa prova **cega** (corrigida sem saber a raça).
4. **O que está no "tudo o mais".** A diferença bruta de notas mistura discriminação com diferenças de aprendizado, comportamento e escola. Cada coluna das tabelas do artigo mantém constante um desses fatores a mais, como a Lição 2.2 fez com o QI.

Os capítulos seguintes da trilha dão as ferramentas para cada passo: regressão múltipla (caps. 2 e 3), testes (cap. 4), dummies (cap. 7), erro de medida e *proxies* (cap. 9), efeitos fixos (caps. 13 e 14) e variáveis instrumentais (cap. 15).

---

## 8. Glossário

| Termo em português | Em inglês | Significado |
|---|---|---|
| Econometria | econometrics | Métodos estatísticos para responder perguntas econômicas com dados |
| Análise empírica | empirical analysis | Estudo que usa dados para testar uma teoria ou medir uma relação |
| Modelo econômico | economic model | Relação entre variáveis vinda da teoria, como salário = f(educ, exper, treino) |
| Modelo econométrico | econometric model | Modelo econômico com forma definida e termo de erro, como salário = β₀ + β₁educ + ... + u |
| Parâmetro | parameter | Número desconhecido do modelo (os β) que queremos estimar |
| Termo de erro | error term, disturbance | u: tudo que afeta y e não está no modelo |
| Dados não experimentais, observacionais | nonexperimental, observational data | Dados em que ninguém sorteou quem recebe o quê |
| Dados experimentais | experimental data | Dados de um experimento, em que o tratamento foi sorteado |
| Experimento aleatório | randomized experiment | Estudo em que o sorteio decide quem recebe o tratamento |
| Grupo de controle | control group | Quem não recebeu o tratamento e serve de comparação |
| Corte transversal | cross-sectional data | Unidades diferentes observadas num mesmo momento |
| Série temporal | time series data | Uma unidade observada ao longo do tempo |
| Cortes transversais agrupados | pooled cross sections | Cortes transversais de anos diferentes, com unidades diferentes, numa só base |
| Dados em painel, longitudinais | panel data, longitudinal data | As mesmas unidades observadas em vários períodos |
| Painel balanceado | balanced panel | Painel em que todas as unidades aparecem em todos os períodos |
| Amostragem aleatória | random sampling | Cada unidade da população tem a mesma chance de ser sorteada |
| Frequência dos dados | data frequency | Intervalo entre observações de uma série: anual, trimestral, mensal... |
| Variável binária, dummy | binary variable, dummy variable | Variável que vale 0 ou 1 |
| Efeito causal | causal effect | Quanto y muda quando x muda e nada mais muda |
| *Ceteris paribus* | *ceteris paribus* | "Tudo o mais constante" |
| Causalidade reversa, simultaneidade | reverse causality, simultaneity | y também afeta x |
| Fator confundidor | confounder | Variável que afeta x e y ao mesmo tempo |
| IPC, índice de preços ao consumidor | CPI, consumer price index | Custo de uma cesta fixa de compras; usado para corrigir valores pela inflação |
| Ponto percentual | percentage point | Diferença entre duas porcentagens (15,4% − 10,7% = 4,7 p.p.) |

---

## 9. Mapa: guia × livro

| Lição do guia | Seção do livro | Exemplo, tabela ou exercício do livro |
|---|---|---|
| Seção 2 | 1.1 e 1.2 | Exemplos 1.1 (modelo econômico do crime) e 1.2 (treinamento e produtividade) |
| 1.1 | 1.3 | Corte transversal; Tabela 1.1 (WAGE1) |
| 1.2 | 1.3 | Série temporal; Tabela 1.3 (salário mínimo em Porto Rico, PRMINWGE). A base volta no capítulo 10. |
| 1.3 | 1.3 | Cortes transversais agrupados; Tabela 1.4. A HPRICE3 volta no capítulo 13. |
| 1.4 | 1.3 | Dados em painel; Tabela 1.5 (crime em cidades). CRIME2 e WAGEPAN voltam nos capítulos 13 e 14. |
| 1.5 | 1.3 | Resumo das estruturas de dados |
| 2.1 | 1.4 | Exemplo 1.5 (polícia e crime) |
| 2.2 | 1.4 | Exemplo 1.4 (retorno da educação) |
| 2.3, 2.4 | 1.2 e 1.4 | Exemplo 1.2 (treinamento profissional); experimento aleatório × dados observacionais |
| 2.5 | 1.4 | Exemplo 1.3 (adubo e colheita) |
| Exercícios 1 a 6 | Cap. 1 | Exercícios em computador C1 a C6 |

As lições 1.3 e 1.4 usam bases do livro com a mesma estrutura das Tabelas 1.4 e 1.5, não necessariamente as mesmas bases. A Tabela 1.2 (crescimento econômico entre países) não tem lição própria: é outro exemplo de corte transversal.

**Próximo passo da trilha:** [capítulos 2 e 3](../cap02-03-regressao/GUIA.md) (regressão simples e múltipla), que transformam a ideia de "comparar pessoas parecidas" da Lição 2.2 numa ferramenta: a regressão por MQO.
