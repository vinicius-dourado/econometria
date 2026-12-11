# Guia didático: aprendendo econometria com "Racial Discrimination in Grading"

Este guia é para quem nunca estudou econometria. Ele usa a replicação de Botelho, Madeira e Rangel (2015) para mostrar, com dados reais de alunos brasileiros, como economistas respondem a uma pergunta difícil. Nenhum termo técnico aparece sem explicação, e todo número vem acompanhado do que ele quer dizer.

**Como usar.** Leia a seção 1 inteira antes de qualquer outra: ela ensina a ler os números que aparecem no resto do guia. Depois siga as lições em ordem. Cada lição traz a saída do script [`codigo/08_licoes.py`](codigo/08_licoes.py) e uma explicação linha a linha. Se puder, rode o script e acompanhe:

```bash
python codigo/08_licoes.py
```

As lições usam só alunos brancos e negros (151.525 alunos) e modelos menores que os do artigo, para que cada ideia apareça isolada. No fim de cada lição, o quadro **"No artigo"** mostra onde a mesma ideia aparece nas tabelas originais.

## Sumário

1. [Antes de começar: como ler os números](#1-antes-de-começar-como-ler-os-números)
2. [A pergunta do artigo](#2-a-pergunta-do-artigo)
3. [Lição 0: conhecendo os dados](#3-lição-0-conhecendo-os-dados)
4. [Lição 1: a regressão mais simples possível](#4-lição-1-a-regressão-mais-simples-possível)
5. [Lição 2: comparar alunos parecidos (controles)](#5-lição-2-comparar-alunos-parecidos-controles)
6. [Lição 3: comparar colegas da mesma turma (efeito fixo)](#6-lição-3-comparar-colegas-da-mesma-turma-efeito-fixo)
7. [Lição 4: quanta incerteza há no número (erro-padrão)](#7-lição-4-quanta-incerteza-há-no-número-erro-padrão)
8. [Lição 5: quando a régua está torta (erro de medida)](#8-lição-5-quando-a-régua-está-torta-erro-de-medida)
9. [Lição 6: consertando a régua (variáveis instrumentais)](#9-lição-6-consertando-a-régua-variáveis-instrumentais)
10. [Lição 7: quando o resultado é sim ou não (probabilidade linear)](#10-lição-7-quando-o-resultado-é-sim-ou-não-probabilidade-linear)
11. [Lição 8: o efeito muda de um grupo para outro? (interações)](#11-lição-8-o-efeito-muda-de-um-grupo-para-outro-interações)
12. [Lendo as tabelas do artigo](#12-lendo-as-tabelas-do-artigo)
13. [O que o artigo prova e o que não prova](#13-o-que-o-artigo-prova-e-o-que-não-prova)
14. [Exercícios](#14-exercícios)
15. [Glossário](#15-glossário)
16. [Onde estudar no Wooldridge](#16-onde-estudar-no-wooldridge)

---

## 1. Antes de começar: como ler os números

### Média e desvio-padrão

A **média** é a soma dos valores dividida pela quantidade. Se cinco alunos tiraram 4, 5, 6, 7 e 8, a média é 6.

O **desvio-padrão** (abreviado **DP**) mede o quanto os valores costumam se afastar da média. Notas como 5, 6, 6, 6, 7 têm DP pequeno (todas perto de 6). Notas como 2, 4, 6, 8, 10 têm DP grande. Nesta base, o DP da nota de Matemática é **1,7 ponto**: um aluno "típico" está a cerca de 1,7 ponto da média, para cima ou para baixo.

### z-score: medir em desvios-padrão

A base do artigo não traz a nota de 0 a 10. Traz a nota transformada em **z-score**:

$$z = \frac{\text{nota} - \text{média}}{\text{DP}}$$

O z-score diz quantos desvios-padrão o aluno está acima (positivo) ou abaixo (negativo) da média. Um aluno com z = 0 está exatamente na média. Com z = 1, está 1 DP acima, ou seja, cerca de 1,7 ponto acima. Com z = −0,5, está meio DP abaixo, cerca de 0,85 ponto abaixo.

Economistas usam z-score porque ele permite comparar coisas medidas em escalas diferentes. A prova cega vai de 0 a 500 e a nota do professor de 0 a 10. Em z-score, as duas ficam na mesma régua.

**Tabela de conversão deste guia.** Descobrimos, ao replicar, que cada ponto da nota de 0 a 10 vale 0,596 no z-score. Logo, para converter um resultado em DP para pontos na nota, divida por 0,596 (ou multiplique por 1,68):

| Resultado em DP | Em pontos na nota de 0 a 10 | Onde aparece |
|---|---|---|
| −0,338 | −0,57 ponto | Diferença bruta entre negros e brancos |
| −0,094 | −0,16 ponto | Tabela 1, coluna 4 |
| −0,040 | −0,07 ponto | Tabela 1, coluna 7 |
| −0,020 | −0,03 ponto | Tabela 2, coluna 5 (resultado principal) |

### O que é uma regressão

Uma **regressão** é uma conta que procura a melhor fórmula para prever uma variável a partir de outras. A variável que queremos explicar se chama **variável dependente**: aqui, a nota que o professor deu. As outras são as **variáveis explicativas**: raça, nota na prova cega e assim por diante.

A fórmula tem a forma:

$$\text{nota} = \text{intercepto} + \text{coeficiente}_1 \times \text{variável}_1 + \text{coeficiente}_2 \times \text{variável}_2 + \dots + \text{erro}$$

- O **intercepto** é a previsão quando todas as variáveis explicativas valem zero.
- Cada **coeficiente** diz quanto a previsão muda quando aquela variável aumenta uma unidade, *com as outras variáveis da fórmula mantidas iguais*.
- O **erro** é tudo que a fórmula não explica: sorte, humor do professor, coisas que não medimos.

O método mais comum para achar os coeficientes é o **MQO**, sigla de *mínimos quadrados ordinários*. Ele escolhe os coeficientes que deixam os erros, ao quadrado, o menor possível.

### Variável dummy

Uma **dummy** é uma variável que só vale 0 ou 1. A variável `negro` vale 1 para alunos que se declaram negros e 0 para os demais. Numa regressão, o coeficiente de uma dummy é **a diferença média entre quem tem 1 e quem tem 0**. O grupo com 0 (aqui, os brancos) é chamado de **categoria de referência**.

### Erro-padrão, intervalo de confiança, estatística t e valor-p

Um coeficiente é calculado a partir de uma amostra. Com outros alunos, daria um número um pouco diferente. Esses quatro conceitos medem essa incerteza:

- **Erro-padrão (EP):** o tamanho típico da variação do coeficiente de uma amostra para outra. Nas tabelas, aparece entre parênteses abaixo do coeficiente.
- **Intervalo de confiança de 95% (IC):** coeficiente ± 1,96 × EP. É a faixa de valores compatíveis com os dados. Um coeficiente de −0,020 com EP de 0,005 tem IC de −0,030 a −0,010.
- **Estatística t:** coeficiente ÷ EP. Diz quantos erros-padrão o coeficiente está longe de zero. Se |t| > 1,96, o IC não inclui o zero.
- **Valor-p:** a probabilidade de encontrar um coeficiente tão longe de zero *se o efeito verdadeiro fosse zero*. Um valor-p de 0,01 significa que isso aconteceria só 1 vez em 100.

As **estrelas** resumem o valor-p: \*\*\* para menos de 1%, \*\* para menos de 5% e \* para menos de 10%. Quando um coeficiente tem estrelas, dizemos que ele é **estatisticamente significativo**: dificilmente seria fruto do acaso.

> **Significativo não quer dizer grande.** Com 277 mil alunos, até diferenças minúsculas são detectadas com precisão. Sempre pergunte também se o número é grande o bastante para importar na prática.

### Exemplo completo de leitura

Suponha a saída `coef. de negro = -0.0200, erro-padrão = 0.0050`. Em português:

1. **Sinal:** negativo, então alunos negros recebem notas *menores*.
2. **Tamanho:** 0,020 DP, cerca de 0,03 ponto na nota de 0 a 10.
3. **Incerteza:** t = −0,020 ÷ 0,005 = −4. Como |−4| > 1,96, a diferença é significativa. O IC vai de −0,030 a −0,010 e não inclui o zero.
4. **Conclusão:** há uma diferença pequena, mas que dificilmente é fruto do acaso.

---

## 2. A pergunta do artigo

**Professores dão notas menores a alunos negros do que a alunos brancos que sabem a mesma quantidade de Matemática?**

A parte difícil é "que sabem a mesma quantidade". No Brasil, alunos negros têm, em média, mães com menos escolaridade, menos recursos em casa e notas menores em provas padronizadas, por causa de desigualdades que começam muito antes da escola. Uma diferença de notas pode refletir essas desigualdades, e não um tratamento injusto do professor.

O ideal seria saber que nota *o mesmo aluno* teria se fosse branco e todo o resto continuasse igual. Essa situação imaginária se chama **contrafactual**, e não dá para observá-la. A econometria tenta chegar perto dela comparando alunos que são parecidos em tudo o que conseguimos medir.

**A ideia dos autores.** Os alunos fazem duas avaliações:

- O **SARESP**, uma prova de **correção cega**: quem corrige não sabe quem é o aluno, nem sua raça.
- A **nota do boletim**, dada pelo professor, que conhece o aluno e sabe sua raça.

Se dois alunos têm o mesmo desempenho na prova cega e o professor dá notas diferentes a eles, essa diferença é candidata a viés do professor. O resto do artigo tenta descartar as outras explicações possíveis.

---

## 3. Lição 0: conhecendo os dados

**O que esta lição faz:** mostra como as notas se distribuem, antes de qualquer conta.

```
Alunos na amostra das lições: 151,525 (28,163 negros e 123,362 brancos)
Quantos alunos tiraram cada nota de Matemática (0 a 10):
  nota  0:     100 alunos
  nota  1:     836 alunos
  nota  2:   2,799 alunos  ###
  nota  3:   4,824 alunos  #####
  nota  4:   5,678 alunos  ######
  nota  5:  54,461 alunos  ############################################################
  nota  6:  30,054 alunos  #################################
  nota  7:  22,889 alunos  #########################
  nota  8:  15,983 alunos  #################
  nota  9:   9,535 alunos  ##########
  nota 10:   4,366 alunos  ####
Média da nota: 6.03   desvio-padrão: 1.69 pontos
```

**Lendo a saída:**

- Cada linha diz quantos alunos tiraram aquela nota. As barras são um gráfico rudimentar: quanto maior, mais alunos.
- **36% dos alunos tiraram exatamente 5**, a nota mínima para passar de ano. Há muito poucas notas 4, logo abaixo. Isso sugere que muitos professores "arredondam para cima" quem está perto de reprovar. O artigo chama isso de *social promotion* (promoção social).
- A média é 6,0 e o DP é 1,7 ponto, valores que usaremos o tempo todo para traduzir resultados.

**Por que isso importa:** antes de rodar qualquer regressão, olhe os dados. Esse amontoado no 5 é um detalhe que nenhum coeficiente revela sozinho, e ajuda a entender por que o artigo também estuda a chance de ser aprovado (Lição 7).

---

## 4. Lição 1: a regressão mais simples possível

**Pergunta em palavras:** qual a diferença entre a nota média de alunos negros e brancos?

**Modelo:** $\text{nota} = \text{intercepto} + \text{coef} \times \text{negro} + \text{erro}$

```
Média da nota, brancos: 6.136 pontos
Média da nota, negros:  5.570 pontos
Diferença:              -0.566 pontos

Regressão: nota_z = intercepto + coef x negro
  intercepto = 0.0963   coef. de negro = -0.3376   erro-padrão = 0.0068
```

**Lendo a saída linha a linha:**

| Número | O que é | O que significa |
|---|---|---|
| 6,136 e 5,570 | Médias calculadas diretamente | Brancos tiram, em média, 6,1; negros, 5,6 |
| −0,566 | Diferença das médias | Negros tiram, em média, 0,57 ponto a menos |
| intercepto = 0,0963 | Previsão quando negro = 0 | É a média dos brancos em z-score: 0,1 DP acima da média geral |
| coef. de negro = −0,3376 | Quanto a previsão muda quando negro passa de 0 para 1 | Negros estão 0,34 DP abaixo dos brancos, ou seja, 0,34 × 1,68 = **0,57 ponto**, a mesma diferença da linha acima |
| erro-padrão = 0,0068 | Incerteza do coeficiente | t = −0,3376 ÷ 0,0068 ≈ −50: a diferença está muito longe de ser acaso. IC de 95% vai de −0,351 a −0,324 |

**A lição:** uma regressão com uma única dummy não faz nada além de comparar duas médias. O coeficiente é a diferença entre os grupos.

**O que este número NÃO diz:** que o professor discrimina. Essa diferença bruta mistura tudo: diferenças de aprendizado, de condições de vida e, possivelmente, de tratamento. As próximas lições tentam separar essas partes.

> **No artigo:** Tabela 1, colunas 1 e 2. Médias de 0,10 e −0,24, diferença de −0,338.

---

## 5. Lição 2: comparar alunos parecidos (controles)

**Pergunta em palavras:** entre alunos que tiraram a *mesma* nota na prova cega, quanto menor é a nota que o professor dá aos negros?

Para responder, colocamos a prova cega na fórmula. Isso se chama **controlar** pela prova, e a variável adicionada se chama **controle**.

```
(a) nota ~ negro                 : coef. de negro = -0.3376
(b) nota ~ negro + prova cega    : coef. de negro = -0.1948, coef. da prova = 0.4031
(c) prova cega ~ negro           : coef. de negro = -0.3543
```

O til (~) se lê "explicada por". "nota ~ negro + prova cega" é a regressão da nota usando raça e prova como variáveis explicativas.

**Lendo a saída linha a linha:**

| Linha | Número | O que significa |
|---|---|---|
| (a) | −0,3376 | A diferença bruta da Lição 1: 0,57 ponto |
| (b) | coef. de negro = −0,1948 | **Entre alunos com a mesma nota na prova cega**, negros recebem 0,19 DP (0,33 ponto) a menos do professor |
| (b) | coef. da prova = 0,4031 | Entre alunos da mesma raça, cada 1 DP a mais na prova cega vem acompanhado de 0,40 DP (0,68 ponto) a mais na nota do professor |
| (c) | −0,3543 | Na prova cega, que ninguém corrige sabendo a raça, negros também ficam 0,35 DP abaixo dos brancos |

A diferença caiu de 0,57 para 0,33 ponto. Por quê? Porque parte da diferença bruta vinha do fato de alunos negros, em média, terem ido pior na prova cega. Quando comparamos alunos com a mesma prova, essa parte sai da conta.

### A fórmula do viés de variável omitida

Quando deixamos de fora uma variável que importa e que está relacionada com a variável de interesse, o coeficiente fica distorcido. Essa distorção se chama **viés de variável omitida**, e tem uma fórmula exata:

$$\text{viés} = (\text{efeito da variável omitida}) \times (\text{diferença dessa variável entre os grupos})$$

Com os números da saída:

```
Fórmula do viés: 0.4031 x (-0.3543) = -0.1428, igual a (a) - (b) = -0.1428.
Ou seja, 42% da diferença bruta se explica pela diferença na prova cega.
```

- 0,4031 é o efeito da prova sobre a nota, da linha (b).
- −0,3543 é o quanto negros ficam atrás na prova, da linha (c).
- O produto, −0,1428, é exatamente o quanto o coeficiente de negro "encolheu" de (a) para (b). Não é aproximação: é uma identidade matemática.

> **Regra prática para o sinal do viés.** A prova aumenta a nota (efeito +) e negros têm prova menor (diferença −). Mais vezes menos dá menos: omitir a prova faz a diferença racial parecer *mais negativa* do que é entre alunos de mesmo desempenho.

### Cuidado: nem todo controle é bom

O artigo também controla pela nota do professor no ano anterior. Mas essa nota foi dada por outro professor, que também pode ter discriminado. Controlar por ela pode esconder parte do efeito que queremos medir. Uma variável que é *consequência* daquilo que estudamos se chama **mau controle** (*bad control*). Os autores sabem disso (nota 17 do artigo) e dizem que, por isso, suas estimativas são **conservadoras**: o efeito verdadeiro pode ser maior.

> **No artigo:** Tabela 1, colunas 4 a 7. Cada coluna adiciona um bloco de controles, e a diferença vai de −0,094 (só prova e características do aluno) a −0,045 (com a nota do ano anterior) e −0,040 (com família e comportamento). Em pontos: 0,16, 0,08 e 0,07.

---

## 6. Lição 3: comparar colegas da mesma turma (efeito fixo)

**Pergunta em palavras:** a diferença continua quando comparamos só alunos *da mesma turma*, avaliados pelo mesmo professor?

**O problema que isso resolve.** Professores têm critérios diferentes: uns dão notas altas, outros são rigorosos. Se alunos negros estivessem concentrados em turmas de professores rigorosos, veríamos uma diferença racial mesmo que nenhum professor tratasse alunos de forma desigual dentro da sala.

**A solução: efeito fixo de turma.** Medimos cada aluno em relação à média da sua turma. Se a turma tem média 7 e o aluno tirou 6, ele fica com −1. Assim, o rigor do professor, a escola e o bairro, que são iguais para toda a turma, somem da comparação.

```
Com efeito fixo de turma:                       coef. de negro = -0.1922
Sem efeito fixo, dados centrados na turma:      coef. de negro = -0.1922
Sem efeito fixo, dados originais (lição 2b):    coef. de negro = -0.1948
```

**Lendo a saída:**

- **Linhas 1 e 2 são iguais.** "Incluir efeito fixo de turma" é exatamente o mesmo que subtrair a média da turma de cada variável e rodar a regressão nos resultados. Essa subtração se chama **transformação within** (dentro do grupo).
- **Linha 3 é quase igual.** Sem o efeito fixo, a diferença era −0,195 DP (0,327 ponto). Com ele, −0,192 DP (0,322 ponto).

**O que concluímos:** a diferença racial praticamente não muda ao comparar só colegas de turma. Ela não vem de alunos negros estarem em turmas com professores mais rigorosos. Ela acontece *dentro* da sala de aula.

> **Limite do efeito fixo:** ele remove o que é igual para toda a turma, mas não o que diferencia colegas entre si. Diferenças de comportamento entre dois alunos da mesma sala continuam sendo uma explicação alternativa possível.

> **No artigo:** Tabela 1, coluna 3, e todas as colunas seguintes ("Classroom fixed effects: Yes"). São 10.614 turmas.

---

## 7. Lição 4: quanta incerteza há no número (erro-padrão)

**Pergunta em palavras:** quão confiantes podemos estar no coeficiente −0,192?

```
EP clássico            : 0.00577   estatística t =  -33.3   IC 95% = [-0.2035, -0.1809]
EP robusto (White)     : 0.00568   estatística t =  -33.8   IC 95% = [-0.2033, -0.1811]
EP agrupado por turma  : 0.00582   estatística t =  -33.0   IC 95% = [-0.2036, -0.1808]
```

**Lendo a saída:** o coeficiente é o mesmo nas três linhas. O que muda é a fórmula usada para calcular o erro-padrão, que depende do que supomos sobre os erros:

| Tipo de EP | O que supõe | Quando usar |
|---|---|---|
| **Clássico** | Todos os alunos têm a mesma variabilidade de erro, e os erros são independentes | Quase nunca em dados reais |
| **Robusto (White)** | A variabilidade pode ser diferente entre alunos, mas os erros são independentes | Padrão mínimo hoje |
| **Agrupado por turma** (*cluster*) | Erros de alunos da mesma turma podem andar juntos | Quando há grupos que compartilham algo, como professor e sala |

**Por que agrupar.** Alunos da mesma turma compartilham professor, colegas e horário. Se o professor estava de mau humor no dia da prova, todos sofrem juntos. Os erros deles não são independentes. A fórmula clássica ignora isso e costuma mostrar uma incerteza menor do que a real. O EP agrupado corrige o problema.

**Neste caso** os três dão quase o mesmo resultado, porque o efeito fixo de turma já absorve boa parte do que os colegas compartilham. Em outros estudos, agrupar pode dobrar ou triplicar o erro-padrão. Por segurança, o artigo agrupa por turma em todas as tabelas.

**A estatística t de −33** diz que o coeficiente está a 33 erros-padrão de distância do zero. Para comparação, 1,96 já bastaria para chamá-lo de significativo a 5%.

### Testes F: vários coeficientes de uma vez

O teste t olha um coeficiente por vez. Às vezes queremos saber se um *grupo* de variáveis importa, como as sete variáveis de família. O **teste F** testa a hipótese de que todos os coeficientes do grupo são zero ao mesmo tempo. Um F grande, com valor-p próximo de zero, diz que o grupo importa.

> **No artigo:** os parênteses de todas as tabelas são EPs agrupados por turma. As linhas "Controls (f-stats [p-value])" da Tabela 1 são testes F. Por exemplo, "Family background 148,04 [0,00]" diz que a família importa para a nota, mesmo que incluí-la quase não mude a diferença racial (de −0,045 para −0,043). *Uma variável pode ser significativa sem mudar a resposta para a nossa pergunta.*

---

## 8. Lição 5: quando a régua está torta (erro de medida)

**O problema.** A prova cega é uma medida *imperfeita* do quanto o aluno sabe. É uma prova de um único dia, e o aluno pode ter tido sorte, azar, dor de cabeça. O professor, ao contrário, observa o aluno o ano inteiro. Podemos pensar assim:

$$\text{nota na prova cega} = \text{o que o aluno realmente sabe} + \text{ruído}$$

Esse ruído se chama **erro de medida**. A teoria diz que ele causa dois estragos:

1. O coeficiente da prova fica **menor do que deveria**. Isso se chama **atenuação**.
2. Outras variáveis relacionadas ao conhecimento, como raça, "absorvem" a parte do conhecimento que a prova não mediu.

**O experimento da lição.** Pegamos a prova e somamos ruído aleatório, cada vez maior, para ver os dois efeitos acontecerem:

```
 tamanho do ruído (DP) | coef. prova | coef. negro | negro em pontos
                   0.0 |      0.4113 |     -0.1922 |          -0.322
                   0.5 |      0.3246 |     -0.2140 |          -0.359
                   1.0 |      0.1972 |     -0.2425 |          -0.407
                   2.0 |      0.0779 |     -0.2747 |          -0.461
```

**Lendo a saída:**

- **Linha 0,0:** a prova original, sem ruído extra. Igual à Lição 3.
- **Coluna "coef. prova":** cai de 0,41 para 0,08. Com uma régua cada vez pior, a prova parece importar cada vez menos para a nota do professor. É a atenuação.
- **Coluna "coef. negro":** a diferença racial cresce de 0,32 para 0,46 ponto, só porque pioramos a régua. Nada mudou no comportamento dos professores.

**Por que isso é grave para o artigo:** a prova real *já tem* algum ruído. Então parte da diferença que encontramos nas lições anteriores pode ser só conhecimento mal medido, e não discriminação. A próxima lição mostra como os autores lidam com isso.

---

## 9. Lição 6: consertando a régua (variáveis instrumentais)

**A ideia.** Temos outra medida do conhecimento do aluno: a **prova cega do ano anterior**. Ela também tem ruído, mas um ruído *diferente*, de outro dia e de outra prova. A parte da prova de 2010 que pode ser prevista pela prova anterior é, então, "conhecimento sem o ruído de 2010".

Uma variável usada dessa forma se chama **instrumento**. Para funcionar, ela precisa de duas propriedades:

1. **Relevância:** precisa estar relacionada com a variável mal medida. Quem foi bem no ano passado tende a ir bem neste ano. Isso pode ser testado.
2. **Exogeneidade:** não pode afetar a nota do professor por nenhum outro caminho além do conhecimento do aluno. Isso não pode ser testado diretamente; é preciso argumentar.

**O método, em dois passos.** Ele se chama **MQ2E**, mínimos quadrados em dois estágios:

1. **Primeiro estágio:** prever a prova de 2010 usando a prova anterior.
2. **Segundo estágio:** usar essa previsão, no lugar da prova original, para explicar a nota do professor.

```
1º estágio (prova 2010 ~ prova anterior + negro): coef. do instrumento = 0.0135, t = 194.4, F = t² = 37,790
2º estágio à mão:   coef. prova = 0.7973, coef. negro = -0.0978, EP negro = 0.00588 (ERRADO)
IV2SLS (pacote):    coef. prova = 0.7973, coef. negro = -0.0978, EP negro = 0.00643 (correto)
MQO, para comparar: coef. prova = 0.4113, coef. negro = -0.1922
```

**Lendo a saída linha a linha:**

| Linha | Número | O que significa |
|---|---|---|
| 1º estágio | coef. = 0,0135 | Cada ponto a mais na prova anterior (escala 0 a 500) prevê +0,0135 DP na prova de 2010. 50 pontos a mais na prova anterior preveem +0,68 DP |
| 1º estágio | F = 37.790 | Mede a força do instrumento. A regra prática pede F > 10. Este é fortíssimo |
| 2º estágio à mão | coef. prova = 0,797 | Usando a prova "limpa", seu efeito quase dobra em relação ao MQO (0,411) |
| 2º estágio à mão | coef. negro = −0,098 | A diferença racial cai pela metade: de 0,32 para 0,16 ponto |
| 2º estágio à mão | EP = 0,00588 | **Errado.** A conta manual trata a previsão como se fosse um dado observado e subestima a incerteza |
| IV2SLS | EP = 0,00643 | O mesmo coeficiente, com o EP corrigido pelo pacote estatístico |

**O que concluímos:** cerca de metade da diferença que o MQO mostrava era erro de medida, e não discriminação. Mas a outra metade continua lá, e é estatisticamente significativa. Na prática, sempre use um pacote para IV, nunca a conta em dois passos feita à mão.

### Mais instrumentos que o necessário: GMM e teste J

O artigo usa vários instrumentos: provas anteriores de Matemática, Leitura e Ciências. Quando há mais instrumentos do que variáveis a corrigir, dizemos que o modelo é **sobreidentificado**. Isso traz duas coisas:

- Um estimador mais eficiente, o **GMM** (*método generalizado dos momentos*), que combina os instrumentos da melhor forma possível.
- Um teste extra, o **teste J de Hansen**. Se todos os instrumentos são bons, eles devem apontar para a mesma resposta. Um valor-p alto (acima de 0,10) indica que eles concordam entre si.

> **No artigo:** Tabela 2, colunas 4 e 5. Com IV, a diferença racial cai de −0,040 para **−0,020** (0,03 ponto), e o efeito da prova sobe de 0,099 para 0,498. O teste J vale 0,672 com valor-p de 0,41: não há sinal de problema com os instrumentos. Atenção: passar no teste J é necessário, mas não garante que os instrumentos sejam bons (nota 16 do artigo).

---

## 10. Lição 7: quando o resultado é sim ou não (probabilidade linear)

**Pergunta em palavras:** entre alunos com a mesma prova cega, qual a diferença na *chance de ser aprovado*?

A variável dependente agora vale 100 se o aluno foi aprovado (nota ≥ 5) e 0 se não foi. Uma regressão comum (MQO) com uma variável assim se chama **modelo de probabilidade linear**. O coeficiente é lido como uma diferença de probabilidade, em **pontos percentuais**.

```
aprovado (0 ou 100) ~ negro + prova: coef. de negro = -3.704  (EP 0.214)
```

**Lendo a saída:**

- **−3,704:** com a mesma prova cega, a chance de aprovação de um aluno negro é 3,7 pontos percentuais menor. Por exemplo: 87% em vez de 91%.
- **Pontos percentuais × por cento.** Se a reprovação passa de 10% para 13,7%, ela subiu **3,7 pontos percentuais**, mas **37%** em termos relativos. Confundir os dois é um erro muito comum.
- Para comparar: 13,7% dos alunos negros são reprovados.

**Vantagens do modelo:** é simples e se lê diretamente. **Desvantagem:** pode prever probabilidades abaixo de 0 ou acima de 100. Os modelos *logit* e *probit* evitam isso, ao custo de serem mais difíceis de interpretar.

> **No artigo:** Tabela 2, colunas 6 e 7, já com todos os controles e IV. Negros têm 0,57 ponto percentual a menos de chance de aprovação e 1,1 ponto percentual a menos de chance de ficar acima da mediana da turma. Como a reprovação média de alunos negros é de cerca de 14%, os autores calculam que isso representa um aumento de cerca de 4% na reprovação de um aluno negro típico.

---

## 11. Lição 8: o efeito muda de um grupo para outro? (interações)

**A teoria.** Existem duas explicações possíveis para a diferença que sobrou:

- **Discriminação estatística:** o professor sabe pouco sobre um aluno novo e usa a raça como "pista" do desempenho esperado, com base em médias de grupo. Se for isso, a diferença deve **diminuir** quando o professor já conhece o aluno de anos anteriores, porque ele passa a julgar pelo que vê.
- **Comportamento não medido:** alunos negros se comportariam, em média, de forma diferente na sala, e os dados não captam isso. Se for isso, a diferença **não deve depender** de há quanto tempo o professor conhece o aluno.

**Como testar: interação.** Multiplicamos a dummy `negro` pela dummy `conhece` (vale 1 se o professor já deu aula ao aluno antes). Esse produto se chama **interação**, e seu coeficiente mede *quanto a diferença racial muda* quando o professor conhece o aluno.

```
coef. de negro                  = -0.1948  (EP 0.0066)
coef. de negro x conhece        = 0.0111  (EP 0.0140)
diferença quando já conhece     = -0.1837
```

**Lendo a saída linha a linha:**

| Número | O que significa |
|---|---|
| coef. de negro = −0,1948 | A diferença racial quando o professor **não** conhece o aluno: 0,33 ponto |
| coef. de negro × conhece = 0,0111 | A **mudança** na diferença quando o professor já conhece. Positivo: a diferença fica um pouco menor |
| −0,1948 + 0,0111 = −0,1837 | A diferença racial quando o professor **já** conhece o aluno |
| EP da interação = 0,0140 | t = 0,0111 ÷ 0,0140 = 0,8, menor que 1,96. Neste modelo simples, não dá para afirmar que a mudança é diferente de zero |

**No modelo completo do artigo o resultado é outro:**

| | Professor já conhece | Primeiro ano juntos | Diferença |
|---|---|---|---|
| Diferença racial (DP) | −0,005 (EP 0,010) | −0,024\*\*\* (EP 0,006) | −0,019\* (EP 0,012) |

Com todos os controles e o IV, a diferença racial **desaparece** quando o professor já conhece o aluno (−0,005, sem estrelas) e existe quando não conhece (−0,024, com três estrelas). Esse é o padrão que a discriminação estatística prevê. Note que a diferença entre os dois grupos só é significativa a 10% (uma estrela), uma evidência moderada.

**A lição sobre especificação:** nosso modelo simples não encontra o efeito, mas o completo encontra. Resultados podem depender dos controles incluídos e do tratamento do erro de medida. É por isso que replicar com cuidado importa.

### Testes de falsificação

E se os alunos que repetem o professor forem simplesmente diferentes dos outros? Os autores fazem dois testes em que o efeito **não deveria** aparecer, chamados **testes de falsificação** ou **placebo**:

- Usam o tempo de convivência com o professor de **Português**, que não dá a nota de Matemática. Resultado: diferença de −0,001, ou seja, nada.
- Usam o fato de o professor de Matemática ser o mesmo **no ano seguinte**. O futuro não pode afetar a nota de hoje. Resultado: diferença de 0,005, de novo nada.

Se o método encontrasse "efeito" nessas situações impossíveis, ele seria suspeito. Como não encontra, o resultado principal fica mais convincente.

> **No artigo:** Tabela 4. Painel A é o teste principal; painéis B e C são as falsificações.

---

## 12. Lendo as tabelas do artigo

As tabelas de artigos de economia seguem um formato padrão. Usando a Tabela 1 como exemplo:

```
                          (1)       (2)        (3)        (4)    ...   (7)
Black                   −0.24   −0.338***  −0.296***  −0.094***     −0.040***
                                 (0.007)    (0.006)    (0.005)       (0.004)
Proficiency in math                                    0.208***      0.099***
                                                       (0.004)       (0.003)
Classroom fixed effects            No         Yes        Yes           Yes
Family background                  No         No         No          20.58 [0.00]
```

- **Cada coluna é uma regressão diferente.** Da esquerda para a direita, os modelos vão ficando mais completos.
- **Cada linha é uma variável.** Só aparecem as de interesse. Os controles ficam resumidos embaixo.
- **Número sem parênteses:** o coeficiente. **Número entre parênteses:** o erro-padrão. **Estrelas:** significância.
- **"Yes/No":** se aquele grupo de controles está ou não no modelo. Quando há um número no lugar do "Yes", ele é o teste F do grupo, com o valor-p entre colchetes.
- **A leitura que importa é horizontal:** veja como o coeficiente de interesse muda de coluna para coluna, conforme os controles entram. Aqui: −0,338 → −0,296 → −0,094 → ... → −0,040. A maior queda acontece na coluna 4, quando a prova cega entra.

Os arquivos em [`resultados/`](resultados/) trazem as tabelas replicadas, com os valores publicados ao lado para comparação.

---

## 13. O que o artigo prova e o que não prova

**O que os dados sustentam:**

- Entre alunos da mesma turma, com a mesma proficiência e comportamento observados, negros recebem notas de Matemática cerca de **0,02 DP menores** (0,03 ponto na nota de 0 a 10).
- Essa penalidade equivale a ir 0,04 DP pior na prova cega (−0,020 ÷ 0,498).
- A diferença se concentra em alunos que o professor ainda não conhece, o que é consistente com discriminação estatística.

**É muito ou pouco?** Por aluno e por ano, é pequeno. Mas notas se acumulam ao longo dos anos, pesam em decisões de aprovação e afetam a autoestima e as expectativas dos alunos. Somadas a dezenas de milhares de alunos, diferenças pequenas podem ter consequências grandes.

**O que continua em aberto:**

- **Variáveis não observadas.** O professor pode ver coisas que os dados não registram. A Lição 8 e os testes de falsificação reduzem essa preocupação, mas não a eliminam.
- **Ameaça do estereótipo** (nota 10 do artigo). Se alunos negros se saem relativamente melhor na prova cega do que nas provas do professor, por fatores psicológicos, isso também geraria uma diferença sem viés do professor.
- **Validade externa.** Os dados são de alunos do 8º ano da rede estadual paulista em 2010. Não sabemos se o resultado vale para outros estados, séries ou anos.

---

## 14. Exercícios

Os exercícios usam a base e os scripts desta pasta. Comece copiando `codigo/08_licoes.py` para um notebook. Para cada resultado, escreva uma frase em português dizendo o que ele significa, como fizemos nas lições.

1. **Médias.** Calcule a diferença bruta entre alunos *pardos* e brancos. Ela é maior ou menor que a dos negros? Converta para pontos na nota de 0 a 10.
2. **Prever o sinal do viés.** Repita a Lição 2 trocando a prova pela variável "mãe com superior completo" (`pq_momccoll`). *Antes* de rodar, use a regra do sinal para prever se a diferença racial vai aumentar ou diminuir. Acertou?
3. **Ordem dos controles.** Na Tabela 1, inclua a família *antes* da nota do ano anterior. A diferença racial cai na mesma proporção? Leia a nota 14 do artigo para entender por que a ordem importa.
4. **Atenuação na fórmula.** Num modelo simples, o erro de medida multiplica o coeficiente por $\lambda = \frac{\text{variância da prova}}{\text{variância da prova} + \text{variância do ruído}}$. Calcule λ para cada linha da Lição 5 (a variância da prova é cerca de 1) e compare com a queda observada no coeficiente.
5. **Instrumento fraco.** Na Lição 6, use como instrumento apenas a prova de Ciências de 2008 (`profic_cien2008`). Qual o F do primeiro estágio? O coeficiente de negro muda muito?
6. **Pontos percentuais.** Na Lição 7, calcule a taxa de reprovação dos alunos brancos. Expresse a diferença para os negros em pontos percentuais e em por cento.
7. **Testar uma diferença.** Professores negros têm coeficiente −0,016 (sem estrelas) e brancos −0,020 (com estrelas) na Tabela 3. Isso prova que professores brancos discriminam mais? Monte uma regressão com a interação "negro × professor negro" para testar.
8. **Desafio.** Na Lição 8, adicione um bloco de controles por vez e, por fim, o IV. Em que passo a interação passa a ser negativa?

---

## 15. Glossário

| Termo | Em inglês | Significado em uma frase |
|---|---|---|
| Atenuação | attenuation bias | Coeficiente puxado para zero porque a variável foi medida com ruído |
| Categoria de referência | base category | O grupo com valor 0 na dummy, contra o qual os outros são comparados |
| Ceteris paribus | ceteris paribus | "Com tudo o mais constante": o efeito de uma variável com as outras fixas |
| Coeficiente | coefficient | Quanto a previsão muda quando a variável aumenta uma unidade |
| Contrafactual | counterfactual | O que teria acontecido numa situação que não ocorreu |
| Controle | control variable | Variável incluída para comparar observações parecidas |
| Desvio-padrão (DP) | standard deviation (SD) | Distância típica dos valores em relação à média |
| Discriminação estatística | statistical discrimination | Usar a média de um grupo para julgar um indivíduo, por falta de informação |
| Dummy | dummy variable | Variável que vale 0 ou 1 |
| Efeito fixo | fixed effect | Comparar observações só dentro do mesmo grupo (aqui, a turma) |
| Erro de medida | measurement error | Diferença entre o valor medido e o valor verdadeiro |
| Erro-padrão (EP) | standard error (SE) | Incerteza de um coeficiente |
| EP agrupado | clustered standard error | Erro-padrão que permite que observações do mesmo grupo tenham erros parecidos |
| Estatística t | t-statistic | Coeficiente ÷ erro-padrão |
| GMM | generalized method of moments | Estimador que combina vários instrumentos da forma mais eficiente |
| Instrumento | instrument | Variável usada para isolar a parte "limpa" de outra variável |
| Intercepto | intercept | Previsão quando todas as variáveis explicativas valem zero |
| Intervalo de confiança | confidence interval | Faixa de valores compatíveis com os dados |
| Interação | interaction | Produto de duas variáveis; mede se o efeito de uma depende da outra |
| Mau controle | bad control | Controle que é consequência daquilo que se estuda |
| MQO | OLS (ordinary least squares) | Método padrão de regressão |
| MQ2E | 2SLS (two-stage least squares) | Regressão com instrumento, em dois estágios |
| Ponto percentual | percentage point | Diferença absoluta entre porcentagens (de 10% para 13% = 3 p.p.) |
| Probabilidade linear | linear probability model | MQO com variável dependente que vale 0 ou 1 |
| Regressão | regression | Fórmula que prevê uma variável a partir de outras |
| Significância estatística | statistical significance | Quando um resultado dificilmente seria fruto do acaso |
| Sobreidentificação | overidentification | Ter mais instrumentos do que variáveis a corrigir |
| Teste de falsificação | placebo test | Teste em que o efeito não deveria aparecer |
| Teste F | F-test | Testa se vários coeficientes são zero ao mesmo tempo |
| Teste J | Hansen J test | Testa se os instrumentos concordam entre si |
| Transformação within | within transformation | Subtrair a média do grupo de cada variável |
| Valor-p | p-value | Probabilidade de um resultado tão extremo se o efeito verdadeiro fosse zero |
| Variável dependente | dependent variable | A variável que queremos explicar |
| Viés de variável omitida | omitted variable bias | Distorção por deixar de fora uma variável relevante e relacionada |
| z-score | z-score | Distância da média medida em desvios-padrão |

---

## 16. Onde estudar no Wooldridge

Os capítulos são de *Introductory Econometrics: A Modern Approach*, de Jeffrey Wooldridge. A numeração é a mesma da 5ª à 7ª edição.

| Tema | Lição deste guia | Capítulo |
|---|---|---|
| Regressão simples, intercepto e coeficiente | 1 | 2 |
| Regressão múltipla e viés de variável omitida (seção 3.3) | 2 | 3 |
| Erro-padrão, testes t e F, intervalos de confiança | 4 | 4 |
| Polinômios (seção 6.2) | — | 6 |
| Dummies, interações e probabilidade linear | 1, 7, 8 | 7 |
| Erro-padrão robusto | 4 | 8 |
| Erro de medida (seção 9.4) | 5 | 9 |
| Efeitos fixos | 3 | 13 e 14 |
| Variáveis instrumentais, MQ2E e sobreidentificação | 6 | 15 |
| Logit e probit | 7 | 17 |

Para erro-padrão agrupado e GMM, a referência é o livro avançado do mesmo autor, *Econometric Analysis of Cross Section and Panel Data* (capítulos 8 e 20).

---

## Apêndice: polinômios e efeito marginal

O artigo não usa a prova cega como uma linha reta. Ele usa um **polinômio de 4ª ordem**: a prova, a prova ao quadrado, ao cubo e à quarta, mais combinações com a prova de Leitura. Isso deixa a relação entre prova e nota ser uma curva, como mostra a [Figura 1](resultados/figura1_lowess.png).

Com uma curva, nenhum coeficiente sozinho é "o efeito da prova", porque o efeito muda conforme o ponto da curva. O artigo reporta a **inclinação da curva** (o **efeito marginal**) no ponto da nota média dos alunos negros. É o "Proficiency in math" das tabelas. Por exemplo, 0,498 na Tabela 2 quer dizer que, nesse ponto, 1 DP a mais na prova cega vem acompanhado de 0,50 DP (0,84 ponto) a mais na nota do professor.

O cálculo, para quem conhece derivadas: a inclinação de $b_1 z + b_2 z^2 + b_3 z^3 + b_4 z^4$ é $b_1 + 2 b_2 z + 3 b_3 z^2 + 4 b_4 z^3$. O erro-padrão dessa combinação sai pelo **método delta**. Veja a função `efeito_marginal_prof` em [`codigo/comum.py`](codigo/comum.py).
