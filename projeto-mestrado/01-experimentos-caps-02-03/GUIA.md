# Primeiros experimentos do projeto de mestrado: emendas e gestão de coalizão (caps. 2 e 3)

Este guia aplica o que os capítulos 2 e 3 do Wooldridge ensinam (regressão simples, regressão múltipla, viés de variável omitida e parcialização) à pergunta do mestrado: **a impositividade e a cota fixa das emendas afetaram a gestão de coalizão do governo?**

Os experimentos são **exploratórios**. Eles servem para treinar o método nos nossos dados e para ver onde a pergunta é difícil, não para concluir. Três limites valem para tudo o que segue:

1. **Sem inferência.** Os capítulos 2 e 3 não ensinam erros-padrão, testes nem intervalos de confiança (isso é o cap. 4). Uma diferença de 0,1 ponto percentual pode ser puro ruído. Nenhum número aqui é "significativo" ou "não significativo".
2. **Correlação, não efeito.** Nenhum desenho abaixo isola um efeito causal. O guia diz, em cada caso, por que não.
3. **Dados de emendas incompletos.** Os empenhos vêm do detalhe do Portal da Transparência que está no `chamberofdeputiesBrazil`, cuja carga não terminou (o próprio `emendas-parlamentares` estima que 20 a 30% do empenhado individual e de bancada está fora). O RP-9 (relator) não está em nenhuma base. Ver a seção 6.

As hipóteses que o projeto quer testar (ditas por você nesta conversa):

| | Hipótese | Experimento |
|---|---|---|
| A | O governo ficou mais fraco: menos apoio nas votações de seu interesse | 1 e 2 |
| B | Mudou **com quem** o governo negocia | 2 e 3 |
| C | As **outras moedas** (pastas, RP-8, RP-9) ganharam peso | 4 |
| D | O governo passou a depender mais de **líderes e caciques** | 3 |

## Como rodar

```bash
# o chamberofdeputiesBrazil precisa estar clonado ao lado do econometria
# (ou aponte CHAMBER_DIR para ele)
pip install -r requirements.txt duckdb openpyxl
cd projeto-mestrado/01-experimentos-caps-02-03
python codigo/rodar_tudo.py      # monta o painel e roda os quatro experimentos
```

A saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt). Cada resultado vem seguido de linhas `->` com a leitura do número.

## Sumário

1. [Os dados: o painel deputado × ano](#1-os-dados-o-painel-deputado--ano)
2. [Experimento 1: o apoio caiu depois da EC 86?](#2-experimento-1-o-apoio-caiu-depois-da-ec-86)
3. [Experimento 2: mais emendas, mais apoio?](#3-experimento-2-mais-emendas-mais-apoio)
4. [Experimento 3: quem recebe mais emendas?](#4-experimento-3-quem-recebe-mais-emendas)
5. [Experimento 4: as outras moedas](#5-experimento-4-as-outras-moedas)
6. [O que os dados ainda não deixam fazer](#6-o-que-os-dados-ainda-não-deixam-fazer)
7. [O que aprendemos e os próximos passos](#7-o-que-aprendemos-e-os-próximos-passos)
8. [Exercícios](#8-exercícios)

---

## 1. Os dados: o painel deputado × ano

Script: `codigo/00_montar_painel.py`. Cada linha é **um deputado num ano** (e num governo, porque 2016 tem Dilma e Temer). São 11.464 linhas e 1.758 deputados, de 2007 a 2026. É um **painel** (cap. 1): os mesmos deputados aparecem em vários anos.

| Variável | O que é | Unidade | De onde vem |
|---|---|---|---|
| `apoio_gov` | Fração das votações nominais de Plenário em que o deputado votou como o governo orientou | 0 a 1 (0,80 = 80% das votações) | `votos` do chamberofdeputiesBrazil; orientação do governo só oficial ou da bancada "Governo" |
| `apoio_div` | A mesma fração, só nas votações em que o partido orientou o contrário do governo | 0 a 1 | idem |
| `na_base` | Fração das votações em que o partido do deputado tinha ministério | 0 a 1 | `dados/gabinetes` (Ipea) |
| `lider` | Foi Líder de partido, bloco ou federação no ano | 0 ou 1 | `lideres` |
| `pres_comissao` | Presidiu comissão permanente no ano | 0 ou 1 | `deputados_orgaos` |
| `emendas_mi` | Soma dos empenhos das emendas individuais do deputado com data no ano | R$ milhões correntes | detalhe de empenho do Portal (2015 em diante) |

Duas decisões que mudam números, e por quê:

- **O autor da emenda é procurado na legislatura do ano anterior.** A emenda paga em 2019 foi apresentada em 2018, ao orçamento de 2019, por quem era deputado em 2018. Um estreante de 2019 não tem emenda executada em 2019. Por isso, no primeiro ano de cada legislatura (2015, 2019, 2023), cerca de metade dos deputados tem zero.
- **Ligação pelo nome.** O autor aparece como "2732 - ANDRE MOURA". O script compara o nome normalizado com o nome parlamentar e o civil dos deputados. Nomes que casam com mais de um deputado ficam de fora. Resultado: **79,9% do valor** das emendas individuais fica ligado a um deputado. O resto é quase todo de senadores, que não estão na Câmara.

Só entram deputados com pelo menos 20 votações no ano (`MIN_VOTOS_ANO`), para a fração de apoio não ser calculada com 2 ou 3 votos.

---

## 2. Experimento 1: o apoio caiu depois da EC 86?

Script: `codigo/01_apoio_antes_depois.py`. Hipótese A.

**Pergunta causal.** Se as emendas individuais ficassem impositivas, com o resto constante, quanto mudaria o apoio ao governo?

### Lição 1.1: regressão simples com x binário é uma diferença de médias

```
apoio_gov = b0 + b1·pos_ec86 + u        (pos_ec86 = 1 de 2015 em diante)

                 simples
Intercept         0,7989
pos_ec86         -0,0359
R²                 0,006
n                  10649
```

| Número | O que quer dizer |
|---|---|
| 0,7989 | O intercepto é a média de y quando x = 0. De 2007 a 2014, o deputado médio votou com o governo em **79,9%** das votações |
| −0,0359 | Com x binário, b1 é a diferença de médias depois − antes: o apoio médio de 2015 a 2026 é **3,6 pontos percentuais menor** (76,3%) |
| 0,006 | R²: o período explica **0,6%** da variação do apoio. Quase toda a variação está entre deputados dentro do mesmo período |
| 10.649 | Deputado × ano com pelo menos 20 votações |

Isso é o Exemplo 2.4 do livro com um x que só vale 0 ou 1: a reta de MQO liga duas médias.

### Lição 1.2: regressão múltipla, mantendo a base constante

```
                 simples        múltipla
Intercept         0,7989          0,6532
pos_ec86         -0,0359          0,0122
na_base                           0,2279
R²                 0,006           0,244
```

| Número | O que quer dizer |
|---|---|
| 0,2279 | Um deputado cujo partido tem ministério o ano todo (na_base = 1) vota com o governo **22,8 p.p. a mais** do que um de partido sem ministério (na_base = 0), no mesmo período |
| 0,0122 | Com a base constante, a diferença depois − antes **muda de sinal**: +1,2 p.p. |
| 0,244 | Estar na base explica muito mais do apoio (R² de 0,006 para 0,244). O R² nunca cai quando se acrescenta uma variável (Lição 3.4 do guia dos caps. 2-3), mas aqui o salto é grande |

### Lição 1.3: a fórmula do viés de variável omitida, conferida nos nossos números

O cap. 3 (seção 3.3) diz que, se omitimos x₂, o coeficiente da regressão simples é b̃₁ = b̂₁ + b̂₂·δ̃, em que δ̃ é a inclinação de x₂ sobre x₁:

```
b1 simples                            = -0,0359
b1 múltipla                           =  0,0122
b2 (na_base) × delta (na_base ~ pos)  =  0,2279 × -0,2113 = -0,0481
soma b1 múltipla + b2·delta           = -0,0359   (igual ao b1 simples)
```

| Número | O que quer dizer |
|---|---|
| δ̃ = −0,2113 | Depois de 2015, a fração de votos com o partido na base caiu **21,1 p.p.** em média. É sobretudo o governo Bolsonaro, que quase não deu ministérios a partidos |
| b̂₂·δ̃ = −0,0481 | O viés: a regressão simples atribui ao período uma queda de 4,8 p.p. que, na verdade, vem de haver menos deputados da base |

A tabela de sinais do livro (Tabela 3.2) prevê isso: b₂ > 0 e correlação entre x₁ e x₂ negativa dão **viés negativo**. A regressão simples **exagera a queda**.

### Lição 1.4: o limite do desenho antes × depois

```
governo      anos        apoio   na_base
Lula 2       2007-2010   0,827   0,675
Dilma 1      2011-2014   0,771   0,603
Dilma 2      2015-2016   0,707   0,580
Temer        2016-2018   0,840   0,599
Bolsonaro    2019-2022   0,773   0,117
Lula 3       2023-2026   0,720   0,553
```

A dummy `pos_ec86` é, na verdade, "governos Dilma 2, Temer, Bolsonaro e Lula 3" contra "Lula 2 e Dilma 1". Se puséssemos uma dummy por governo, `pos_ec86` seria uma soma exata delas. Isso é **colinearidade perfeita**, e a hipótese RLM.3 do livro proíbe: o MQO não consegue separar as duas coisas. Conclusão: com um único choque que atinge todo mundo ao mesmo tempo, comparar antes e depois só descreve. Repare também que Temer, com a mesma regra de Dilma 2, tem o maior apoio da série. A regra não é o que mais muda o apoio.

![Apoio ao governo por ano](resultados/fig1_apoio_por_ano.png)

A figura mostra o apoio médio (azul) e a fração na base (cinza). Note o período Bolsonaro: a base partidária, medida por ministérios, quase zera, e o apoio continua perto de 76%. Algo além das pastas sustentou o voto nesses anos. É exatamente onde entra o RP-9 (hipótese C), que não temos nos dados.

---

## 3. Experimento 2: mais emendas, mais apoio?

Script: `codigo/02_emendas_e_apoio.py`. Hipóteses A e B. Amostra: 6.568 deputado × ano, 2015 a 2026.

**Pergunta causal.** Se o governo empenhasse R$ 1 milhão a mais nas emendas de um deputado, com o resto constante, quanto subiria o apoio dele?

### Lição 2.1: regressão simples em nível e em log

```
apoio_gov = b0 + b1·emendas_mi + u           b1 = -0,0010   R² = 0,000
apoio_gov = b0 + b1·log(emendas_mi) + u      b1 =  0,0042   R² = 0,000  (só emendas > 0)
```

| Número | O que quer dizer |
|---|---|
| −0,0010 | Cada R$ 1 milhão a mais anda junto com **0,1 p.p. a menos** de apoio. Para R$ 5 milhões, perto da média, 0,5 p.p. a menos |
| 0,0042 | Forma nível-log (Tabela 2.3 do livro): b1/100 é a mudança de y para 1% a mais de x. 10% a mais de emendas andam junto com **0,04 p.p.** de apoio |
| 0,000 | As emendas, sozinhas, não explicam nada da diferença de apoio entre deputados |

O sinal muda entre nível e log, e os dois são minúsculos. Quando a forma funcional muda o sinal, o coeficiente está perto de zero e é instável.

### Lição 2.2: acrescentando base e cargos

```
                 simples    + base    + cargos
emendas_mi       -0,0010   -0,0026    -0,0026
na_base                     0,2090     0,2112
lider                                  0,0521
pres_comissao                          0,0039
R²                 0,000     0,172      0,175
```

| Número | O que quer dizer |
|---|---|
| −0,0026 | Com a base constante, o coeficiente das emendas fica mais negativo |
| 0,085 | Correlação entre emendas e na_base (está na saída). Positiva e pequena: deputados da base têm um pouco mais de emenda executada |
| 0,0521 | Líderes votam com o governo **5,2 p.p. a mais**, com emendas e base constantes |

Viés de variável omitida de novo: na_base aumenta o apoio (b₂ > 0) e anda junto com as emendas (correlação > 0), então a regressão simples dava às emendas um pouco do efeito de estar na base. Tirando esse pedaço, o coeficiente cai.

### Lição 2.3: o tempo como variável omitida

```
ano    apoio_gov   emendas_mi
2016   0,819        5,846
2018   0,839        4,945
2022   0,762        5,178
2025   0,670       11,964
2026   0,723       11,851
```

A correlação entre as médias anuais é −0,37. Em 2025 e 2026 o empenhado dobra (a cota cresceu, e a carga dos dados é mais completa nesses anos) e o apoio ao Lula 3 cai. A regressão anterior mistura duas comparações: entre deputados no mesmo ano e entre anos. A segunda é contaminada por tudo o que muda no tempo.

A saída é comparar deputados **dentro do mesmo ano**, com uma dummy para cada ano. Dummies são o cap. 7, mas a ideia já cabe aqui: cada dummy absorve o que é comum a todos os deputados naquele ano.

```
                 + cargos    + ano
emendas_mi       -0,0026     0,0014
na_base           0,2112     0,2731
lider             0,0521     0,0457
R²                0,175      0,281
```

| Número | O que quer dizer |
|---|---|
| 0,0014 | Dentro do mesmo ano, com base e cargos constantes, R$ 1 milhão a mais anda junto com **0,14 p.p.** de apoio. R$ 5 milhões, com 0,7 p.p. |
| 0,2731 | Estar na base vale **27 p.p.** de apoio, quase 200 vezes o efeito de R$ 1 milhão de emendas |

Essa comparação é a primeira evidência descritiva a favor da leitura de Figueiredo e Limongi: o partido (aqui, estar na base) pesa muito mais que a emenda individual. Mas ainda não é efeito causal: a direção pode ser a inversa (o governo executa primeiro para quem já o apoia) e falta a ideologia do deputado.

### Lição 2.4: parcialização (Frisch-Waugh-Lovell)

```
b1 da múltipla:                          0,001417
b1 de apoio_gov ~ resíduo das emendas:   0,001417
```

O passo a passo: (1) regredir as emendas em base, cargos e anos; (2) guardar o resíduo, que é a parte das emendas que essas variáveis não explicam; (3) regredir o apoio nesse resíduo. A inclinação é idêntica à da múltipla. É a seção 3.2 do livro ("interpretação de parcialização"): a regressão múltipla usa só a variação de x que sobra depois de tirar os controles. É isso que "manter o resto constante" quer dizer na conta.

![Parcialização](resultados/fig2_parcializacao.png)

### Lição 2.5: só nas votações em que partido e governo divergem

Nessas votações, seguir o governo é desobedecer o partido. O apoio médio é baixo, **12,4%**. O coeficiente das emendas, dentro do ano e com os controles, é 0,23 p.p. por R$ 1 milhão. O de `lider` é **−5,8 p.p.**: quando o partido diverge do governo, o líder segue o partido. Esse é o desfecho preferido do 4-c.1 do seu desenho de pesquisa, porque é onde o "comprar o voto" teria de aparecer.

---

## 4. Experimento 3: quem recebe mais emendas?

Script: `codigo/03_quem_recebe.py`. Hipóteses B e D. Aqui a emenda é o **y**. A pergunta é para quem o dinheiro anda mais rápido, não qual o efeito dele no voto. Ficam de fora os primeiros anos de cada legislatura, em que estreantes têm zero por construção.

### Lição 3.1: a cota fixa iguala os deputados?

```
ano   média (R$ mi)   desvio-padrão   coef. de variação
2016   6,26            2,39            0,38
2018   5,18            2,13            0,41
2020   4,75            2,70            0,57
2022   5,44            3,27            0,60
2024   7,82            6,46            0,83
2026  12,26            6,66            0,54
```

| Número | O que quer dizer |
|---|---|
| 0,38 | Coeficiente de variação (desvio-padrão ÷ média) de 2016: o deputado típico fica 38% acima ou abaixo da média. Serve para comparar a desigualdade entre anos com médias diferentes |
| 0,39 → 0,60 → 0,64 | Médias de 2016-18, 2020-22 e 2024-26. A desigualdade de execução entre deputados **aumentou** depois de 2020 |

Se a cota impositiva igualasse a execução, o coeficiente seria pequeno e estável. Ele sobe. Duas leituras possíveis, que este dado não separa: (a) o momento e o ritmo da execução continuaram discricionários e mais desiguais; (b) a carga incompleta do detalhe dos empenhos não é igual entre anos e deputados. Separar as duas exige o gold completo do `emendas-parlamentares`.

### Lição 3.2: a mesma regressão em três governos

```
emendas_mi = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + dummies de ano + u

                 Dilma 2/Temer   Bolsonaro    Lula 3
na_base           0,1787         -0,3114     -0,3940
lider            -0,2409          0,1222     -1,2182
pres_comissao     0,9579          0,6002      0,2758
apoio_gov         0,7341          0,5989      0,9055
R²                0,039           0,031       0,086
n                 1856            1594        1549
```

| Número | O que quer dizer |
|---|---|
| 0,7341 (Dilma 2/Temer) | Votar 100% com o governo em vez de 0%, com base e cargos constantes, anda junto com **R$ 0,73 milhão** a mais de emenda empenhada no ano. Os três governos têm coeficiente positivo, entre 0,60 e 0,91 |
| 0,9579 | Presidir comissão anda junto com R$ 0,96 milhão a mais em Dilma 2/Temer. O valor cai nos governos seguintes |
| −1,2182 (Lula 3) | No Lula 3, ser líder anda junto com R$ 1,2 milhão **a menos** em emendas individuais |
| 0,03 a 0,09 | R²: base, cargos, voto e ano explicam de 3% a 9% da diferença de execução entre deputados |

Leitura com cautela, porque ainda não temos erros-padrão: diferenças entre colunas podem ser ruído. Ainda assim, três padrões ficam como pistas para o projeto:

- **O apoio ao governo prevê mais execução nos três governos.** Isso é compatível com o governo ainda usando o momento da execução como recompensa (o desenho 6-c.1), e também com o caminho inverso.
- **Estar na base deixa de prever mais emenda depois de 2019.** Se o governo passou a negociar voto a voto e não partido a partido, é isso que se esperaria (hipótese B).
- **Líderes recebem menos emenda individual no Lula 3.** Uma explicação a investigar: os líderes passaram a ser recompensados por outra moeda (RP-8, indicações em comissão), não pela individual (hipóteses C e D).

---

## 5. Experimento 4: as outras moedas

Script: `codigo/04_outras_moedas.py`. Hipótese C.

```
ano   individual   bancada   RP-8 autorizado   gabinete     proporcionalidade
2019   3,51         2,37        —              Bolsonaro-1   12,4
2022   3,33         2,47      0,33             Bolsonaro-7   17,3
2023   7,63         2,46      6,90             Lula 3-1      74,2
2024   5,46         3,09     14,24             Lula 3-4      71,1
2025   8,66         5,53     11,50             Lula 3-8      75,9
```
(R$ bilhões correntes; individual e bancada incompletos)

| Número | O que quer dizer |
|---|---|
| 0,33 → 6,90 → 14,24 | O RP-8 (emendas de comissão) autorizado salta de R$ 0,33 bi em 2022 para R$ 14,2 bi em 2024, logo depois que o STF derrubou o RP-9 (dez./2022) |
| 12,4 a 17,3 | O índice de proporcionalidade (0 a 100) mede quanto a divisão de ministérios acompanha o tamanho das bancadas. Bolsonaro quase não distribuiu pastas a partidos |

O salto do RP-8 é o padrão que a hipótese C prevê: a negociação migra para a moeda que continuou discricionária. Mas o RP-9 de 2020-2022 não está em nenhuma base deste repositório, e sem ele não dá para dizer quanto do RP-9 virou RP-8.

### Lição 4.1: regressão com 20 observações

```
apoio médio do ano = b0 + b1·proporcionalidade + u      (2007-2026)
b1 = 0,0002   R² = 0,006   n = 20
```

| Número | O que quer dizer |
|---|---|
| 0,0002 | 10 pontos a mais de proporcionalidade andam junto com **0,2 p.p.** de apoio médio. Praticamente nada |
| 0,006 | A proporcionalidade não explica a variação do apoio entre anos |

O resultado nulo é informativo do jeito errado: os anos Bolsonaro têm proporcionalidade perto de zero e apoio de 76%, e puxam a reta para baixo. Isso diz que, nesses anos, outra moeda (o RP-9, de novo) fazia o papel das pastas. Uma regressão com 20 anos também é frágil: um ano atípico muda a reta, e os anos não são independentes entre si (é série temporal, caps. 10 a 12).

![Moedas](resultados/fig4_moedas.png)

---

## 6. O que os dados ainda não deixam fazer

| Lacuna | Afeta | Como resolver |
|---|---|---|
| Detalhe dos empenhos incompleto (20 a 30% do empenhado RP-6/RP-7 fora) | Experimentos 2 e 3: erro de medida em x, que tende a puxar os coeficientes para zero, e não é aleatório (concentra-se em FNS e DNIT) | Rodar `python -m incremental.portal detalhe` no emendas-parlamentares e ler o gold (`fato_parte`, `dim_autor`) |
| Sem data do pagamento (só do empenho) | Não dá para testar o momento da liberação em torno de votações (6-c.1) | `siga_pagamento` do gold (datas de pagamento 2015-2026) |
| RP-9 ausente | Experimento 4 e o período Bolsonaro | Extrair o RP-9 do SIGA Brasil (o mesmo formato do arquivo de RP-8) e os apoiadores (`ponte_emenda_apoiador`) |
| Sem emendas antes de 2015 | Não há "antes" da EC 86 para as emendas | SIOP/SIGA de 2008-2014 |
| Sem ideologia do deputado | Variável omitida importante em todos | Pontos ideais estimados com votações anteriores (o 6-c.1 já prevê) |
| Senadores fora | 20% do valor individual | Fora do escopo da Câmara, a menos que o projeto inclua o Senado |

---

## 7. O que aprendemos e os próximos passos

**Sobre o método (caps. 2 e 3):**

- Com x binário, a regressão simples é uma diferença de médias (Experimento 1).
- O viés de variável omitida tem sinal previsível, e conferimos a fórmula b̃₁ = b̂₁ + b̂₂·δ̃ nos nossos números: omitir a base fazia a EC 86 parecer reduzir o apoio, e com a base o sinal se inverte.
- Um choque que atinge todos ao mesmo tempo é colinear com a troca de governo. Comparar antes e depois não identifica o efeito da regra.
- A regressão múltipla compara usando só a variação que sobra depois dos controles (parcialização). Por isso a escolha dos controles muda tanto o resultado.

**Sobre a pergunta (pistas, não resultados):**

- **A.** O apoio médio não caiu de forma clara com a EC 86, depois de considerar a base. A variação entre governos é maior que a variação entre regras. Entre deputados, a associação entre emendas e apoio é pequena e some quando se compara gente do mesmo partido no mesmo ano (Exercício 2).
- **B.** Depois de 2019, estar na base deixa de prever mais execução de emendas; o voto individual continua prevendo.
- **C.** O RP-8 explode quando o RP-9 acaba, e o apoio no governo Bolsonaro se manteve sem pastas. As duas coisas apontam para moedas discricionárias substituindo as pastas e a emenda individual.
- **D.** Líderes votam mais com o governo, mas, quando o partido diverge, seguem o partido. No Lula 3, recebem menos emenda individual. A hipótese precisa de uma medida das moedas que passam pelos líderes (RP-8, relatorias, comissões).

**O que os próximos capítulos da trilha trazem para o projeto:**

| Capítulo | Para quê |
|---|---|
| 4 | Erros-padrão e testes: saber quais das diferenças acima são maiores que o ruído |
| 7 | Dummies e interações: testar se o coeficiente das emendas ou da base **mudou** depois de cada choque (dose × pós) |
| 9 | Erro de medida em x (a carga incompleta) e proxies (ideologia) |
| 13 e 14 | Efeitos fixos de deputado e de votação: comparar o deputado com ele mesmo, que é o núcleo dos desenhos 4-c.1 e 6-c.1 |
| 15 | Variáveis instrumentais, se aparecer algo que mude a execução sem mudar o voto (por exemplo, impedimentos técnicos da prefeitura) |

---

## 8. Exercícios

Tente em Python antes de abrir a resposta. Carregue o painel com `import pandas as pd; d = pd.read_parquet("dados/painel_deputado_ano.parquet")`.

**1.** Refaça o Experimento 1 só com 2011 a 2018 (Dilma 1, Dilma 2 e Temer). O b1 de `pos_ec86` na regressão simples fica maior ou menor que −0,036? Por quê?

<details><summary>Resposta</summary>

O b1 vira **+0,022**: em 2011-2018, o apoio médio depois de 2015 é 2,2 p.p. **maior** que antes. O sinal se inverte só por mudar a janela. A comparação passa a ser Dilma 1 contra Dilma 2 e Temer, e o apoio alto no governo Temer pesa mais que a crise de 2015. É mais uma prova de que a dummy de período mede a troca de governo, não a regra. Código: `comum.mqo("apoio_gov ~ pos_ec86", d[d.ano.between(2011, 2018)])`.
</details>

**2.** No Experimento 2, troque `na_base` por uma dummy de partido (`C(partido)`). O coeficiente das emendas muda muito? O que isso diz sobre o que `na_base` captava?

<details><summary>Resposta</summary>

Com uma dummy por partido (mais cargos e ano), o coeficiente das emendas vai de 0,0014 para **−0,0001**, praticamente zero. Comparando deputados do mesmo partido no mesmo ano, a relação entre emendas e apoio desaparece. Parte do que parecia associação com as emendas era diferença entre partidos (ideologia, organização, relação com o governo) que `na_base` não captava inteira.
</details>

**3.** Calcule à mão o viés da Lição 2.2: regrida `na_base` em `emendas_mi`, multiplique a inclinação pelo coeficiente de `na_base` da múltipla e confira se b1 simples = b1 múltipla + b2·δ.

<details><summary>Resposta</summary>

`delta = comum.mqo("na_base ~ emendas_mi", d).params["emendas_mi"]`. A identidade vale exatamente para a regressão com só esses dois regressores (sem os cargos), como na Lição 1.3.
</details>

**4.** (Sem código.) No Experimento 3, por que não podemos ler o coeficiente de `apoio_gov` como "o governo paga a quem vota com ele"? Escreva duas outras histórias que geram o mesmo coeficiente positivo.

<details><summary>Resposta</summary>

(a) Deputados governistas indicam municípios governados por aliados, que executam mais rápido (a capacidade da prefeitura é a variável omitida). (b) Deputados mais experientes votam mais com o governo e também sabem acelerar a execução (experiência omitida). (c) O pagamento vem antes e muda o voto (a direção oposta à da pergunta do Experimento 3).
</details>

**5.** (Sem código.) Pense no experimento ideal do cap. 1 para a hipótese C. Que dado do mundo real chega mais perto dele?

<details><summary>Resposta</summary>

O ideal seria sortear quais governos podem usar RP-9 e quais não. O mais perto disso é o fim do RP-9 por decisão do STF (dez./2022), que veio de fora do jogo entre governo e Congresso. Comparar partidos que dependiam mais do RP-9 com os que dependiam menos, antes e depois, é uma diferença em diferenças (cap. 13). Para isso é preciso o RP-9 por apoiador.
</details>
