# Guia didático: aprendendo econometria com "Racial Discrimination in Grading"

Este guia usa a replicação de Botelho, Madeira e Rangel (2015) para ensinar econometria a quem está começando. O caminho segue as tabelas do artigo. Cada tabela introduz uma ou duas ferramentas, e cada ferramenta aparece com números reais, calculados pelo código desta pasta.

**Como usar.** Leia uma seção, rode o script indicado e compare a saída com o texto. As demonstrações estão em [`codigo/08_licoes.py`](codigo/08_licoes.py). Elas usam só alunos brancos e negros (151.525 alunos) e modelos menores que os do artigo, para que cada ideia apareça isolada. Os números do artigo completo estão nos arquivos de `resultados/`.

**Pré-requisitos.** Média, variância, correlação e a ideia de que uma regressão ajusta uma reta aos dados. O resto é explicado aqui.

## Sumário

1. [A pergunta e por que ela é difícil](#1-a-pergunta-e-por-que-ela-é-difícil)
2. [Os dados](#2-os-dados)
3. [Regressão com uma dummy é uma diferença de médias](#3-regressão-com-uma-dummy-é-uma-diferença-de-médias)
4. [Controles e viés de variável omitida](#4-controles-e-viés-de-variável-omitida)
5. [Efeitos fixos de turma](#5-efeitos-fixos-de-turma)
6. [Polinômios e efeito marginal](#6-polinômios-e-efeito-marginal)
7. [Erros-padrão, cluster e testes F](#7-erros-padrão-cluster-e-testes-f)
8. [Erro de medida e variáveis instrumentais](#8-erro-de-medida-e-variáveis-instrumentais)
9. [Modelo de probabilidade linear](#9-modelo-de-probabilidade-linear)
10. [Heterogeneidade: estimar por subgrupos](#10-heterogeneidade-estimar-por-subgrupos)
11. [Interações e testes de falsificação](#11-interações-e-testes-de-falsificação)
12. [Como interpretar: o que o artigo prova e o que não prova](#12-como-interpretar-o-que-o-artigo-prova-e-o-que-não-prova)
13. [Exercícios](#13-exercícios)
14. [Glossário](#14-glossário)
15. [Onde estudar no Wooldridge](#15-onde-estudar-no-wooldridge)

---

## 1. A pergunta e por que ela é difícil

**Pergunta:** professores dão notas menores a alunos negros do que a alunos brancos *igualmente capazes*?

A parte difícil é o "igualmente capazes". Se compararmos só as médias, alunos negros têm notas menores. Mas no Brasil eles também têm, em média, mães com menos escolaridade, menos recursos em casa e notas menores em provas padronizadas. Uma diferença nas notas pode refletir essas desigualdades anteriores, e não o julgamento do professor.

O que queremos é um **contrafactual**: que nota esse mesmo aluno teria se fosse branco e tudo o mais fosse igual? Não dá para observar isso. A econometria oferece ferramentas para chegar perto, comparando alunos que são parecidos em tudo o que conseguimos medir.

A ideia central do artigo é engenhosa. O SARESP é uma prova de **correção cega**: quem corrige não sabe a raça do aluno. A nota do boletim, por outro lado, é dada por um professor que sabe. Se dois alunos têm a mesma nota na prova cega e o professor dá notas diferentes a eles, essa diferença é candidata a viés do professor.

> **Para lembrar:** correlação vira evidência causal quando conseguimos descartar as outras explicações. O artigo inteiro é uma sequência de tentativas de descartar explicações alternativas.

## 2. Os dados

- **Unidade de observação:** o aluno. Cada linha da base é um aluno do 8º ano da rede estadual paulista em 2010.
- **Tamanho:** 277.444 alunos em 10.614 turmas de 3.511 escolas.
- **Variável dependente** (a que queremos explicar): nota de Matemática dada pelo professor, padronizada (`zmathg_2010`).
- **Variável de interesse:** o aluno se declara negro (`rstd_black`).
- **Controles:** prova cega de Matemática e Leitura, sexo, idade, nota do ano anterior, família e comportamento.

**Padronização (z-score).** Uma variável padronizada tem média 0 e desvio-padrão 1: $z = (x - \bar{x}) / s_x$. Um coeficiente de −0,02 numa variável assim significa "2% de um desvio-padrão". Isso permite comparar efeitos entre variáveis medidas em escalas diferentes.

**Variáveis dummy** (ou binárias) valem 0 ou 1. Raça entra como quatro dummies: branco, negro, pardo e outra. Na regressão, uma delas fica de fora e vira a **categoria de referência**. Aqui a referência é "branco", então o coeficiente de "negro" mede a diferença entre negros e brancos.

A [Tabela A1](resultados/tabelaA1_descritivas.csv) mostra que negros estão em desvantagem em quase tudo: prova cega (−0,35 DP), escolaridade da mãe, carros, banheiros e comportamento relatado pelos pais. Essa tabela é o primeiro alerta. Qualquer uma dessas diferenças pode contaminar uma comparação ingênua.

## 3. Regressão com uma dummy é uma diferença de médias

**Tabela 1, colunas 1 e 2.** Rode a lição 1:

```
Média da nota do professor, brancos: 0.0963
Média da nota do professor, negros:  -0.2413
Diferença (negros - brancos):        -0.3376
Coeficiente de 'negro' na regressão: -0.3376   intercepto: 0.0963
```

No modelo $\text{nota}_i = \beta_0 + \beta_1 \text{negro}_i + u_i$:

- para brancos (negro = 0), a nota esperada é $\beta_0$, ou seja, a média dos brancos;
- para negros (negro = 1), a nota esperada é $\beta_0 + \beta_1$;
- logo, $\beta_1$ é exatamente a diferença de médias.

Esse é o "raw gap" do artigo: **−0,338 DP**. Ele é grande, mas ainda não diz nada sobre discriminação.

## 4. Controles e viés de variável omitida

**Tabela 1, colunas 4 a 7.** Quando adicionamos a prova cega ao modelo, a diferença cai de −0,338 para −0,094. Com a nota do ano anterior, cai para −0,045. Com família e comportamento, cai para −0,040.

### O que significa "controlar"

O coeficiente de "negro" num modelo com a prova cega responde à pergunta: *entre alunos com a mesma nota na prova cega, qual a diferença média de nota no boletim?* Em linguagem técnica, é o efeito **ceteris paribus**, com as outras variáveis do modelo mantidas fixas.

### A fórmula do viés de variável omitida

Se o modelo verdadeiro é $y = \beta_0 + \beta_1 \text{negro} + \beta_2 \text{prova} + u$ e estimamos o modelo sem a prova, o coeficiente "curto" de negro fica:

$$\tilde\beta_1 = \beta_1 + \beta_2 \cdot \delta_1$$

onde $\delta_1$ é a diferença de prova entre negros e brancos. O viés é o efeito da variável omitida ($\beta_2$) vezes sua correlação com a variável de interesse ($\delta_1$). A lição 2 mostra que isso vale com os dados, até a quarta casa decimal:

```
Regressão curta  (sem prova):  negro = -0.3376
Regressão longa  (com prova):  negro = -0.1948   prova = 0.4031
Regressão auxiliar prova ~ negro:      negro = -0.3543
Viés = efeito da prova x diferença na prova = 0.4031 x -0.3543 = -0.1428
Curta - longa = -0.1428  (idênticos: é uma identidade algébrica)
```

Leitura: a prova aumenta a nota do professor (+0,40) e negros têm prova menor (−0,35). Por isso, omitir a prova faz a diferença racial parecer 0,14 DP maior do que é entre alunos de mesma proficiência.

> **Regra prática para o sinal do viés:** se a variável omitida afeta $y$ positivamente e é negativamente correlacionada com a variável de interesse, o viés é negativo. Treine com outras combinações.

### Cuidado com "bad controls"

Os autores observam (nota 17 do artigo) que alguns controles podem ser, eles próprios, resultado da discriminação. Um exemplo é a nota do ano anterior, que foi dada por um professor que também pode ter discriminado. Controlar por ela pode esconder parte do efeito que queremos medir. Por isso o −0,040 é uma estimativa **conservadora**. Nem todo controle é bom: um controle que é consequência do tratamento distorce a estimativa.

## 5. Efeitos fixos de turma

**Tabela 1, coluna 3.** A diferença bruta vai de −0,338 para −0,296 ao adicionar **efeito fixo de turma**.

### O problema

Professores diferentes têm critérios diferentes. Se alunos negros estudam mais em turmas cujos professores corrigem com mais rigor, a diferença racial vai refletir isso, e não um tratamento desigual *dentro* da turma.

### A solução

Incluir uma dummy para cada uma das 10.614 turmas. Isso equivale a subtrair de cada variável a média da sua turma e rodar a regressão nos desvios (a **transformação within**). O resultado compara apenas alunos *da mesma turma*, avaliados pelo mesmo professor. Tudo o que é comum à turma (o rigor do professor, a escola, o bairro) sai da comparação. A lição 3 mostra que as duas formas dão o mesmo número:

```
Com efeito fixo (pyfixest):                  negro = -0.1922
MQO nos dados centrados na média da turma:   negro = -0.1922  (mesmo número)
Sem efeito fixo (lição 2):                   negro = -0.1948
```

O efeito fixo mudou pouco aqui (−0,195 para −0,192). Isso também é informativo: a diferença racial não vem principalmente de negros estarem em turmas com professores mais rigorosos. O próprio artigo chega à mesma conclusão.

> **Limite do efeito fixo:** ele só remove o que é constante *dentro* da turma. Diferenças entre alunos da mesma turma continuam sendo problema, e é delas que tratam as próximas seções.

## 6. Polinômios e efeito marginal

O artigo não usa a prova de forma linear. Ele usa um polinômio de 4ª ordem: $\beta_1 z + \beta_2 z^2 + \beta_3 z^3 + \beta_4 z^4$, mais interações com a prova de Leitura. Isso permite que a relação entre prova e nota seja curva, como a [Figura 1](resultados/figura1_lowess.png) sugere.

Com um polinômio, nenhum coeficiente isolado é "o efeito da prova". O efeito de aumentar a prova em uma unidade depende de onde o aluno está. Ele é a **derivada**:

$$\frac{\partial \text{nota}}{\partial z} = \beta_1 + 2\beta_2 z + 3\beta_3 z^2 + 4\beta_4 z^3 \;(+\text{termos com Leitura})$$

O artigo avalia essa derivada na nota média dos alunos negros. É o "Proficiency in math" das tabelas (0,208 na coluna 4 da Tabela 1). O erro-padrão sai pelo **método delta**: como a derivada é uma combinação linear dos coeficientes, $\text{Var}(a'\hat\beta) = a' \hat V a$. Veja `efeito_marginal_prof` em [`codigo/comum.py`](codigo/comum.py).

> **Curiosidade da replicação:** o artigo não diz em que ponto a prova de Leitura é avaliada. Testando alternativas, descobrimos que os números publicados usam a média da amostra. Replicar é também isto: decifrar escolhas que o texto não documenta.

## 7. Erros-padrão, cluster e testes F

### Por que o erro-padrão importa

Um coeficiente estimado é uma variável aleatória. Com outra amostra, ele mudaria. O **erro-padrão** mede essa variabilidade. O teste t ($\hat\beta / \text{EP}$) compara o coeficiente com o ruído esperado. As estrelas (\*\*\*) indicam que a hipótese $\beta = 0$ é rejeitada a 1%.

### Por que agrupar (cluster) por turma

A fórmula clássica supõe que os erros de alunos diferentes são independentes. Alunos da mesma turma, porém, compartilham professor, colegas e horário, e seus erros tendem a se mover juntos. Ignorar isso costuma fazer o erro-padrão parecer menor do que é. O erro-padrão **agrupado** (cluster-robust) permite qualquer correlação dentro da turma e supõe independência apenas entre turmas. A lição 4 compara:

```
EP de 'negro', clássico (homocedástico)  : 0.00577
EP de 'negro', robusto (White)           : 0.00568
EP de 'negro', agrupado por turma        : 0.00582
```

Aqui as diferenças são pequenas, porque o efeito fixo de turma já absorve boa parte do que os alunos da turma compartilham. Em outros contextos, o cluster pode multiplicar o erro-padrão por 2 ou 3. A regra é agrupar no nível em que os choques são comuns, ou no nível em que o "tratamento" varia.

### Testes F conjuntos

As tabelas mostram, por exemplo, "Family background 148,04 [0,00]". Isso testa a hipótese de que **todos** os coeficientes de família são zero ao mesmo tempo. Um teste t olha um coeficiente por vez. O F (ou Wald) olha o bloco. O valor-p de 0,00 diz que família importa para a nota, mesmo que, como vimos, incluí-la mude pouco a diferença racial. *Ser estatisticamente significativo e mudar o coeficiente de interesse são coisas diferentes.*

## 8. Erro de medida e variáveis instrumentais

**Tabela 2.** Esta é a parte mais sofisticada do artigo, e a mais importante.

### O problema: a prova cega mede a proficiência com erro

A prova do SARESP é uma medida ruidosa do que o professor avalia. É um único dia, com um formato específico, e o aluno pode ter tido sorte ou azar. O professor, por outro lado, observa o aluno o ano inteiro. Escrevendo $\text{prova} = \text{proficiência} + \text{erro}$, a teoria diz:

1. o coeficiente da prova é **atenuado**, ou seja, puxado para zero;
2. as outras variáveis correlacionadas com a proficiência (como raça) **absorvem** o que a prova não mede.

A lição 5 adiciona ruído artificial à prova para ver isso acontecer:

```
 desvio do ruído | coef. prova | coef. negro
             0.0 |      0.4113 |     -0.1922
             0.5 |      0.3246 |     -0.2140
             1.0 |      0.1972 |     -0.2425
             2.0 |      0.0779 |     -0.2747
```

Quanto mais ruído, menor o coeficiente da prova e maior a diferença racial. Isso é grave para o artigo, porque **erro de medida na prova infla a estimativa de discriminação**. Parte do −0,040 da Tabela 1 pode ser só proficiência mal medida.

### A solução: um instrumento

Um **instrumento** é uma variável que:

1. **Relevância:** é correlacionada com a variável mal medida. Isso pode ser testado.
2. **Exogeneidade:** não tem relação com o erro da equação, e só afeta a nota do professor através da proficiência. Isso não pode ser testado diretamente.

O artigo usa as **provas cegas de anos anteriores**. Elas medem a mesma proficiência, mas com um erro de medida diferente, de outro dia e de outra prova. Se os erros de medida de anos diferentes não estão correlacionados, a parte da prova de 2010 que é prevista pela prova anterior é "proficiência sem o ruído de 2010".

### Mínimos quadrados em dois estágios (MQ2E), à mão

1. **1º estágio:** regrida a prova de 2010 no instrumento e nos controles. Guarde o valor previsto.
2. **2º estágio:** regrida a nota do professor no valor previsto e nos controles.

A lição 6 faz isso:

```
1º estágio: ... Coef. do instrumento = 0.0135, t = 194.4 (F = t² = 37,790)
2º estágio à mão:  prova = 0.7973, negro = -0.0978 (EP 0.00588, ERRADO)
IV2SLS (pacote):   prova = 0.7973, negro = -0.0978 (EP 0.00643, correto)
MQO, para comparar: prova = 0.4113, negro = -0.1922
```

Três lições aqui:

- **O instrumento é forte.** Um F do 1º estágio de 37.790 está muito acima da regra prática de 10. Instrumentos fracos geram estimativas IV enviesadas e imprecisas.
- **O IV desfaz a atenuação.** O coeficiente da prova quase dobra (0,41 para 0,80) e a diferença racial cai pela metade (−0,19 para −0,10). É exatamente o que a teoria do erro de medida prevê.
- **Nunca use o erro-padrão do 2º estágio feito à mão.** Ele trata o valor previsto como se fosse um dado observado. Os pacotes de IV corrigem isso.

No modelo completo do artigo (Tabela 2, coluna 5), o IV reduz a diferença de −0,040 para **−0,020**, que segue estatisticamente significativa.

### GMM e o teste J de sobreidentificação

O artigo tem mais instrumentos (provas anteriores de Matemática, Leitura e Ciências) do que variáveis endógenas. Isso se chama **sobreidentificação**. Duas consequências:

- O estimador usado é o **GMM em dois passos**, uma generalização do MQ2E que pondera os instrumentos de forma eficiente quando os erros são heterocedásticos ou correlacionados na turma.
- É possível fazer o **teste J de Hansen**: se todos os instrumentos são válidos, eles devem "concordar" entre si. O J de 0,672 (valor-p 0,41) não rejeita a validade.

> **Atenção:** um J que não rejeita é condição *necessária*, não *suficiente*, para instrumentos válidos (nota 16 do artigo). Se todos os instrumentos estiverem errados na mesma direção, o teste não detecta.

## 9. Modelo de probabilidade linear

**Tabela 2, colunas 6 e 7.** A variável dependente passa a ser binária: aprovado (nota ≥ 5) ou acima da mediana da turma. Com MQO (ou IV) numa variável 0/1, o coeficiente é uma **variação na probabilidade**. Como aqui a dummy está na escala 0–100, o coeficiente sai em pontos percentuais.

Na coluna 6, −0,568 significa que, entre alunos igualmente proficientes e comportados, negros têm uma probabilidade de aprovação 0,57 ponto percentual menor. Parece pouco, mas a reprovação média é de cerca de 10%, então isso representa um aumento relativo de cerca de 4% na chance de um aluno negro ser reprovado.

Vantagens do modelo de probabilidade linear: é simples, se interpreta direto e funciona com efeitos fixos e IV. Desvantagens: pode prever probabilidades fora de [0, 1] e os erros são necessariamente heterocedásticos (por isso se usa erro-padrão robusto). Logit e probit são as alternativas não lineares.

## 10. Heterogeneidade: estimar por subgrupos

**Tabela 3.** O modelo é reestimado separadamente para cada tipo de professor: objetivo ou subjetivo, branco ou negro, mais velho ou mais jovem, e há mais ou menos tempo na escola.

O teste mais interessante é o primeiro. Se o "viés" fosse, na verdade, comportamento não medido (que professores subjetivos valorizam mais), a diferença racial deveria ser maior entre professores subjetivos. Não é: −0,023 contra −0,021.

> **Erro comum:** ver que um subgrupo tem coeficiente significativo e o outro não, e concluir que eles são diferentes. Professores negros têm −0,016 (não significativo) e brancos −0,020 (significativo), mas os intervalos de confiança se sobrepõem bastante. Para afirmar uma diferença, é preciso testar a *diferença* em si. É isso que a Tabela 4 faz.

## 11. Interações e testes de falsificação

**Tabela 4.** É o argumento mais elegante do artigo.

### A teoria: discriminação estatística

Pela teoria de Altonji e Pierret (2001), se o professor usa raça como *sinal* da proficiência por ter pouca informação sobre o aluno, esse uso deve diminuir à medida que ele conhece melhor o aluno. Se a diferença racial vem de comportamento não medido (e não de discriminação), ela não deve depender de há quanto tempo o professor conhece o aluno.

### A implementação: interações

Todas as variáveis principais são interagidas com um indicador de "o professor já deu aula a este aluno antes". Isso estima, num único modelo, uma diferença racial para quem já conhece e outra para quem não conhece, e permite testar a diferença:

| | Já conhece | Primeiro ano | Diferença |
|---|---|---|---|
| Diferença racial | −0,005 (0,010) | −0,024\*\*\* (0,006) | −0,019\* (0,012) |
| Efeito da prova | 0,603 | 0,461 | −0,142\*\* |

Quando o professor já conhece o aluno, a diferença racial desaparece e a prova pesa mais. Isso é o padrão previsto pela discriminação estatística.

A lição 8 roda uma versão simplificada (sem os demais controles e sem IV) e **não** encontra o efeito: a interação sai 0,011 com EP de 0,014. Esse resultado é uma boa lição em si. Conclusões como essa podem depender da especificação completa, e por isso replicar com cuidado importa.

### Testes de falsificação (placebo)

E se os alunos que repetem o professor forem simplesmente diferentes? Os autores fazem dois testes em que o efeito **não deveria** aparecer:

- **Painel B:** usa o tempo de convivência com o professor de *Português*, que não dá a nota de Matemática. A diferença sai −0,001, ou seja, nada.
- **Painel C:** usa o fato de o professor de Matemática ser o mesmo no *ano seguinte*. O futuro não pode afetar a nota de hoje. A diferença sai 0,005, de novo nada.

Um teste de falsificação bem escolhido é dos argumentos mais convincentes em econometria aplicada: se o método achasse "efeito" onde não pode haver, ele seria suspeito.

## 12. Como interpretar: o que o artigo prova e o que não prova

**O que os dados sustentam:**

- Entre alunos da mesma turma, com a mesma proficiência e comportamento observados, negros recebem notas de Matemática cerca de 0,02 DP menores.
- Isso equivale a uma prova cega 0,04 DP pior (−0,020 / 0,498).
- A diferença se concentra em alunos que o professor ainda não conhece.

**O que continua em aberto:**

- **Variáveis não observadas.** O professor pode ver coisas que os dados não registram. A Tabela 4 e os placebos reduzem essa preocupação, mas não a eliminam.
- **Ameaça do estereótipo** (nota 10 do artigo). Se alunos negros se saem relativamente melhor na prova cega do que nas provas do professor, por motivos psicológicos, isso também gera uma "diferença" sem viés do professor.
- **Validade externa.** São alunos da rede estadual de São Paulo em 2010. O resultado vale para outros estados, outras séries e outros anos? Não sabemos.
- **Tamanho do efeito.** 0,02 DP é pequeno por aluno, mas se acumula ao longo dos anos, pesa em decisões de aprovação e afeta milhares de alunos.

## 13. Exercícios

Os exercícios usam a base e os scripts desta pasta. Comece copiando `codigo/08_licoes.py` para um notebook.

1. **Diferença de médias.** Calcule a diferença bruta entre *pardos* e brancos. Ela é maior ou menor que a dos negros? Por que o artigo foca em negros (veja a nota 6)?
2. **Viés de variável omitida.** Repita a lição 2 trocando a prova pela escolaridade da mãe (`pq_momccoll`). Antes de rodar, preveja o sinal do viés.
3. **Ordem dos controles.** Na Tabela 1, inclua família *antes* da nota passada. A diferença racial muda na mesma proporção? Leia a nota 14 do artigo e Gelbach (2016) sobre por que a ordem importa.
4. **Atenuação na prática.** Na lição 5, a teoria diz que, com ruído de variância $\sigma^2_e$, o coeficiente fica multiplicado por $\lambda = \sigma^2_x / (\sigma^2_x + \sigma^2_e)$ (num modelo simples). Calcule λ para cada nível de ruído e compare com a queda observada.
5. **Instrumento fraco.** Na lição 6, use como instrumento apenas `profic_cien2008` (Ciências de 2008). Qual o F do 1º estágio? Os coeficientes mudam muito?
6. **Probit × probabilidade linear.** Estime a coluna 6 da Tabela 2 por probit (sem efeito fixo e sem IV, para simplificar) e compare o efeito marginal de "negro" com o do MQO.
7. **Testando a diferença.** Na Tabela 3, faça um modelo com interação "negro × professor negro" para testar formalmente se professores brancos e negros discriminam com intensidade diferente.
8. **Desafio.** Reproduza a lição 8 adicionando, um bloco por vez, os controles do modelo completo e depois o IV. Em que passo a interação passa a ser negativa?

## 14. Glossário

| Termo | Inglês | Significado |
|---|---|---|
| Ceteris paribus | ceteris paribus | Com tudo o mais mantido constante |
| Categoria de referência | base category | A dummy omitida, contra a qual as outras são comparadas |
| Efeito fixo | fixed effect | Intercepto próprio de cada grupo (aqui, cada turma) |
| Transformação within | within transformation | Subtrair a média do grupo de cada variável |
| Erro-padrão agrupado | cluster-robust standard error | Erro-padrão que permite correlação dentro dos grupos |
| Viés de variável omitida | omitted variable bias | Distorção causada por deixar de fora uma variável relevante e correlacionada |
| Erro de medida | measurement error | Diferença entre o valor medido e o verdadeiro |
| Atenuação | attenuation bias | Coeficiente puxado para zero pelo erro de medida |
| Instrumento | instrument | Variável correlacionada com a explicativa endógena e não com o erro |
| MQ2E | 2SLS | Mínimos quadrados em dois estágios |
| GMM | generalized method of moments | Método generalizado dos momentos |
| Sobreidentificação | overidentification | Mais instrumentos do que variáveis endógenas |
| Teste J | Hansen J test | Testa se os instrumentos são consistentes entre si |
| Probabilidade linear | linear probability model | MQO com variável dependente binária |
| Método delta | delta method | Erro-padrão de uma função dos coeficientes |
| Discriminação estatística | statistical discrimination | Usar a média do grupo como sinal sobre o indivíduo |
| Teste de falsificação | placebo test | Teste em que o efeito não deveria aparecer |
| Mau controle | bad control | Controle que é, ele próprio, afetado pelo tratamento |

## 15. Onde estudar no Wooldridge

Os capítulos são de *Introductory Econometrics: A Modern Approach*. A numeração é a mesma da 5ª à 7ª edição.

| Tema deste guia | Capítulo |
|---|---|
| Regressão simples, interpretação de coeficientes | 2 |
| Regressão múltipla, ceteris paribus, viés de variável omitida (seção 3.3) | 3 |
| Testes t e F, restrições conjuntas | 4 |
| Polinômios e efeitos marginais (seção 6.2) | 6 |
| Variáveis dummy, interações, probabilidade linear | 7 |
| Heterocedasticidade e erros-padrão robustos | 8 |
| Erro de medida (seção 9.4) | 9 |
| Efeitos fixos | 13 e 14 |
| Variáveis instrumentais, MQ2E e testes de sobreidentificação | 15 |
| Logit e probit | 17 |

Para cluster e GMM, o livro avançado *Econometric Analysis of Cross Section and Panel Data* (Wooldridge, capítulos 8 e 20) é a referência.
