# Custo de governo compra governabilidade? Um guia de painel com efeitos fixos

Na [pasta 03](../03-indice-custo-governo) reconstruímos o **Índice de Custo de Governo (ICG)**: quanto o presidente "gasta", mês a mês, em ministérios, no orçamento das pastas e em emendas para manter a coalizão. A pergunta natural vem logo depois: **esse gasto funciona?** Nos meses em que o governo paga mais, a base vota mais com ele?

Este guia responde com dados de 2007 a 2026 e, no caminho, ensina quatro coisas que valem para qualquer pesquisa com dados no tempo: (1) por que comparar governos não é medir efeito; (2) por que duas séries com tendência quase sempre parecem relacionadas; (3) o que um **efeito fixo** faz e o que ele não faz; (4) por que o erro-padrão tem de ser **agrupado** no nível em que a variável explicativa varia.

Cada número aqui vem dos scripts de `codigo/`; a saída completa, com a leitura de cada número, está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt). Pré-requisitos: capítulos 2-4 do Wooldridge (regressão, MQO, testes) e a [pasta 02](../02-inferencia-cap-04) (erros-padrão agrupados e Newey-West). Efeitos fixos são o assunto do capítulo 14; aqui eles aparecem pela primeira vez na prática.

## Sumário

1. [Duas histórias para a mesma correlação](#1-duas-histórias-para-a-mesma-correlação)
2. [Os dados: o que é uma observação](#2-os-dados-o-que-é-uma-observação)
3. [Armadilha 1: comparar governos](#3-armadilha-1-comparar-governos)
4. [Armadilha 2: duas séries no tempo](#4-armadilha-2-duas-séries-no-tempo)
5. [O painel e os efeitos fixos](#5-o-painel-e-os-efeitos-fixos)
6. [O erro-padrão: quantas observações temos de verdade?](#6-o-erro-padrão-quantas-observações-temos-de-verdade)
7. [Componente por componente](#7-componente-por-componente)
8. [Quem vem antes? Defasagens, placebos e a oposição](#8-quem-vem-antes-defasagens-placebos-e-a-oposição)
9. [Empenho, pagamento e andamento, no tempo da votação](#9-empenho-pagamento-e-andamento-no-tempo-da-votação)
10. [O que fica de pé, e o que não dá para dizer](#10-o-que-fica-de-pé-e-o-que-não-dá-para-dizer)
11. [Exercícios](#11-exercícios)
12. [Glossário](#12-glossário)

---

## 1. Duas histórias para a mesma correlação

Há duas histórias, opostas, sobre custo e apoio:

- **"O custo compra apoio."** O presidente entrega ministérios e libera emendas; os aliados, satisfeitos, votam com ele. Previsão: **mais custo → mais apoio**, e o custo vem **antes** do apoio.
- **"O custo é sintoma."** Quando a base começa a rachar, o presidente **paga mais** para tentar segurá-la (uma pasta nova para um partido insatisfeito, um pacote de emendas antes de uma votação difícil). Previsão: **apoio fraco → mais custo depois**. Olhando só o mesmo mês, custo alto aparece junto com apoio **baixo**.

As duas podem ser verdade ao mesmo tempo, e uma pode esconder a outra. Esse é o problema central de **causalidade reversa** (o "efeito" corre nos dois sentidos) e é por isso que este guia não vai prometer um efeito causal. O que dá para fazer é eliminar as comparações mais enganosas e ver o que sobra.

## 2. Os dados: o que é uma observação

**Unidade de observação: deputado × mês.** Para cada deputado e cada mês, contamos as votações nominais de Plenário em que o governo orientou o voto (orientação oficial ou da bancada do Governo, a mesma convenção das pastas 01 e 02) e calculamos:

> **apoio** = % dessas votações em que o deputado votou como o governo orientou.

Exemplo: um deputado que, em maio, participou de 20 votações com orientação do governo e acompanhou o governo em 18 tem apoio de 18/20 = **90%** em maio. "Obstrução" conta como "Não"; abstenção fica fora. Para a taxa não ser ruído puro, exigimos pelo menos 5 votações no mês.

Ao todo são 1.416.470 votos individuais em 3.660 votações, que viram 71.278 deputado-meses com pelo menos 5 votações.

**A base.** Um deputado é "da base" no mês se o partido dele tinha ministério em mais da metade das votações do mês (gabinetes do Ipea). A base de fato vota muito mais com o governo:

| Governo | Apoio fora da base | Apoio na base | Diferença |
|---|---|---|---|
| Lula 2 | 60,3% | 92,9% | 32,6 p.p. |
| Dilma 1 | 64,8% | 85,8% | 21,0 p.p. |
| Dilma 2 | 51,3% | 77,1% | 25,8 p.p. |
| Temer | 68,9% | 93,3% | 24,4 p.p. |
| Bolsonaro | 74,6% | 93,3% | 18,7 p.p. |
| Lula 3 | 57,7% | 83,3% | 25,7 p.p. |

Lendo a primeira linha: no segundo mandato de Lula, o deputado típico de partido com ministério votou com o governo em 92,9% das vezes; o de fora, em 60,3%. A diferença, 32,6 **pontos percentuais** (p.p., a diferença entre duas porcentagens), é a maior dos seis governos. O resto da análise usa só a base: 34.184 deputado-meses, 1.319 deputados, 156 meses, com apoio médio de 87,7% e **desvio-padrão (DP)** de 18,7 p.p. O DP diz quanto um deputado-mês típico se afasta da média: aqui, uns 19 p.p.

**O custo, mês a mês.** Usamos os componentes da pasta 03: número de ministérios, ministérios entregues a partidos aliados, gasto das pastas sem Previdência em % do PIB, emendas individuais pagas e emendas discricionárias (RP-7, RP-8, RP-9). Gasto e emendas entram em **logaritmo**, como no artigo original; assim uma variação de 0,1 no log é, aproximadamente, uma variação de 10% no valor.

Atenção a um detalhe: o ICG publicado na pasta 03 passa por uma **média móvel centrada 2×12**, que tira a sazonalidade do gasto (dezembro é sempre enorme). Para desenhar a série, ótimo. Para comparar com o voto do mês, péssimo: a média móvel **centrada** do mês de hoje usa os 6 meses anteriores e os **6 meses seguintes**. O ICG "de março" carrega o gasto de setembro. Por isso recalculamos o índice mês a mês, **sem** a média móvel, com os mesmos componentes e pesos (o mês do ano entra como controle, seção 5). O índice vai em **escore z**: 0 é a média de 2007-2026 e 1 é um desvio-padrão acima dela. Todos os coeficientes abaixo se leem como "**p.p. de apoio para 1 DP a mais de custo**".

## 3. Armadilha 1: comparar governos

A primeira coisa que qualquer um faria é pôr lado a lado o custo médio e o apoio médio de cada governo ([`resultados/tab1_governos.md`](resultados/tab1_governos.md)):

| Governo | Apoio da base | ICG ajustado (0-100) | ICG de coalizão (0-100) |
|---|---|---|---|
| Lula 2 | 92,7% | 52,3 | 34,6 |
| Dilma 1 | 85,0% | 56,4 | 31,9 |
| Dilma 2 | 77,2% | 52,8 | 50,4 |
| Temer | 93,3% | 45,8 | 37,7 |
| Bolsonaro | 94,2% | 34,4 | 28,8 |
| Lula 3 | 83,4% | 64,7 | 58,1 |

A correlação entre as duas colunas é **−0,63**: os governos mais caros tiveram a base **menos** fiel. Bolsonaro, o mais barato, teve a base mais fiel (94,2%); Lula 3, o mais caro, uma das menos fiéis (83,4%).

Isso prova que pagar mais **piora** o apoio? Não. São **seis pontos**, e cada governo difere em mil coisas além do custo: o presidente, a agenda (reforma da Previdência não é PEC da Transição), o tamanho da coalizão, a economia, a popularidade. Qualquer uma delas pode mover as duas colunas. Em linguagem do capítulo 3: o custo está correlacionado com **variáveis omitidas** que também afetam o apoio, e o coeficiente fica **viesado**. Seis observações, além disso, mal dão para estimar uma média.

## 4. Armadilha 2: duas séries no tempo

Segunda tentativa: usar todos os meses, não só as médias. A figura mostra as duas séries:

![Apoio da base e ICG, 2007-2026](resultados/fig1_apoio_e_custo.png)

As falhas na linha azul são meses de recesso ou com menos de 20 deputados da base votando (Bolsonaro, por esta régua, quase não tinha base em 2020-2021, porque seus ministros eram sem partido). Regredindo o apoio médio da base no ICG do mês (155 meses):

| Especificação | Coeficiente | EP | p |
|---|---|---|---|
| (a) ICG **com** média móvel | −3,86 | 0,63 | 0,000 |
| (b) ICG do mês, sem média móvel | −2,96 | 0,75 | 0,000 |
| (c) + tendência linear | −2,72 | 0,75 | 0,000 |
| (d) + efeito fixo de governo | −0,66 | 0,86 | 0,444 |
| (e) = (d) com EP de Newey-West | −0,66 | 0,84 | 0,433 |

Como ler (a): num mês com ICG 1 DP acima da média, a base votou com o governo 3,86 p.p. **menos**. **EP** é o erro-padrão, a incerteza da estimativa; **p** é o valor-p, a probabilidade de ver um coeficiente tão longe de zero se o verdadeiro fosse zero. Com p = 0,000, (a) parece um achado sólido.

Mas veja o que acontece:

- de (a) para (b), tirar a média móvel reduz o coeficiente em um quarto: parte do "efeito" era o custo **dos meses seguintes**;
- de (c) para (d), quando comparamos só meses **do mesmo governo** (o **efeito fixo de governo** é uma constante própria para cada governo, que absorve tudo o que é igual em todos os meses daquele mandato), o coeficiente cai de −2,7 para −0,7 e o valor-p sobe para 0,44. Quase toda a relação de (a) a (c) era a comparação entre governos da seção 3, repetida mês a mês;
- (e) usa o erro-padrão de **Newey-West**, que admite que os resíduos de meses vizinhos se parecem (autocorrelação, cap. 12). Aqui quase não muda, porque o apoio mensal oscila muito de um mês para o outro (a correlação dos resíduos de meses seguidos é só 0,12 em (d)).

A lição geral: **duas séries com tendência ou com patamares diferentes por período parecem relacionadas mesmo sem ter nada a ver uma com a outra** (tendências no capítulo 10; "regressão espúria" no capítulo 18). A saída é comparar dentro de períodos parecidos ou olhar variações em vez de níveis. Em **primeiras diferenças** (variação de um mês para o seguinte, dentro do mesmo governo) o sinal até vira: +1,87 p.p. por DP de variação, com p = 0,075 e intervalo que inclui zero. Níveis e variações apontam para lados opostos e nenhum é preciso.

Falta um problema: a média da base mistura deputados diferentes em meses diferentes (quem entra e sai da base, quem falta). O painel resolve isso.

## 5. O painel e os efeitos fixos

Um **painel** acompanha as mesmas unidades (deputados) ao longo do tempo (meses). O modelo principal é:

> apoio_(i,t) = b × ICG_t + a_(i,governo) + m_(mês do ano) + c × ano de eleição_t + erro_(i,t)

- **a_(i,governo)** é um **efeito fixo de deputado × governo**: uma constante para cada par "deputado, governo". Na prática, cada deputado é comparado **com ele mesmo, dentro do mesmo governo**. Some tudo o que não muda nesse par: a ideologia do deputado, o partido, o estado, e também tudo o que é próprio do governo (presidente, tamanho da coalizão, agenda média).
- **m_(mês do ano)**: uma constante para janeiro, outra para fevereiro etc. O gasto público tem sazonalidade forte, e o Congresso também (recesso em janeiro e julho).
- **ano de eleição**: em anos eleitorais o Congresso vota menos e as emendas são pagas antes de julho (pasta 01).

O que sobra para estimar **b** é só isto: **no mesmo governo, nos meses em que o custo estava acima do normal, o mesmo deputado votou mais ou menos com o governo do que nos outros meses?**

A "escada" mostra o que cada camada tira ([`resultados/tab2_painel.md`](resultados/tab2_painel.md)):

| Especificação | Coeficiente | EP | IC 95% | p |
|---|---|---|---|---|
| (1) MQO empilhado, sem efeitos fixos | −2,78 | 0,98 | −4,7 a −0,9 | 0,005 |
| (2) + EF de deputado | −2,02 | 0,99 | −4,0 a −0,1 | 0,043 |
| (3) + EF de governo e de mês do ano | −1,62 | 1,24 | −4,0 a 0,8 | 0,194 |
| (4) EF de deputado × governo | −1,52 | 1,23 | −3,9 a 0,9 | 0,218 |

Lendo a linha (4), o resultado principal: num mês em que o ICG está 1 DP acima do normal **para aquele governo**, o mesmo deputado da base vota com o governo 1,52 p.p. **menos** do que nos outros meses. Mas o **intervalo de confiança de 95%** (IC 95%: a faixa de valores compatíveis com os dados) vai de −3,9 a +0,9 e inclui o zero. Não dá para dizer que o efeito é diferente de zero.

Isso não é o mesmo que "não sabemos nada". O intervalo **exclui** valores acima de +0,9: com estes dados, dá para descartar que um mês 1 DP mais caro venha com a base votando mais de ~1 p.p. a mais com o governo. Para ter escala, 1 p.p. é um vigésimo do DP do apoio (18,7 p.p.). Se o custo comprasse apoio no curto prazo, mês a mês, o efeito seria pequeno demais para aparecer aqui.

**Robustez** (mesma especificação 4):

| Variação | Coeficiente | IC 95% | Leitura |
|---|---|---|---|
| ICG ajustado sem emendas | −1,16 | −4,1 a 1,8 | igual ao principal |
| ICG de coalizão | 0,01 | −2,2 a 2,2 | zero; é a versão mais próxima da pergunta (pastas de aliados e emendas que o governo ainda escolhe) |
| ICG **com** a média móvel | −4,63 | −7,6 a −1,7 | o único "significativo", e é artefato: carrega o custo dos 6 meses seguintes |
| Só votações em que partido e governo orientaram em sentidos opostos | −0,06 | −1,6 a 1,5 | zero, com intervalo estreito; é o teste mais duro de fidelidade |
| Ponderando pelo nº de votações do deputado-mês | −2,27 | −4,6 a 0,1 | mais negativo, nunca positivo |

## 6. O erro-padrão: quantas observações temos de verdade?

O mesmo coeficiente da especificação (4), com cinco erros-padrão diferentes:

| Erro-padrão | EP | p |
|---|---|---|
| homocedástico (a fórmula do cap. 3) | 0,16 | 0,000 |
| robusto à heterocedasticidade (HC1, cap. 8) | 0,16 | 0,000 |
| agrupado por deputado | 0,16 | 0,000 |
| agrupado por mês | 1,27 | 0,233 |
| **agrupado por deputado e por mês** (o usado) | **1,23** | **0,218** |

Com os três primeiros, o coeficiente de −1,52 pareceria "altamente significativo". Com os dois últimos, o EP fica 8 vezes maior e o valor-p vai a 0,22. Qual está certo?

O ICG é **um número por mês**: em maio de 2009, todos os ~300 deputados da base têm o mesmo ICG. As três primeiras fórmulas tratam os 34 mil deputado-meses como se fossem 34 mil "sorteios" independentes do custo. Não são: temos 156 meses, e dentro de cada mês os deputados respondem juntos à mesma agenda, à mesma crise, à mesma notícia. **Agrupar por mês** (cluster, pasta 02) diz à fórmula que as observações do mesmo mês não são independentes. Agrupar também por deputado cuida do fato de que o mesmo deputado se parece consigo mesmo de um mês para o outro. Regra prática: **agrupe pelo menos no nível em que a variável explicativa varia**. Se ela varia só no tempo, o tamanho efetivo da amostra é o número de períodos, não o número de linhas.

## 7. Componente por componente

O índice soma moedas diferentes, e o efeito de uma pode ser anulado por outra na soma. Cada componente sozinho ([`resultados/tab3_componentes.md`](resultados/tab3_componentes.md)):

![Coeficientes por componente](resultados/fig2_componentes.png)

| Componente | Coef. por DP | IC 95% | Na unidade natural | Com tendência por governo |
|---|---|---|---|---|
| Nº de ministérios | −13,32 | −20,7 a −6,0 | −2,15 p.p. por pasta a mais | −6,86 (IC −16,7 a 3,0) |
| Ministérios de aliados | 0,11 | −4,1 a 4,3 | 0,02 p.p. por pasta | −1,04 |
| Gasto sem Previdência (% PIB, log) | 0,17 | −1,8 a 2,2 | 0,06 p.p. por 10% a mais | 1,72 |
| Emendas individuais pagas (log) | −0,70 | −2,2 a 0,8 | −0,05 p.p. por 10% a mais | −0,47 |
| Emendas discricionárias (log) | 0,63 | −1,6 a 2,8 | 0,08 p.p. por 10% a mais | 0,03 |

Gasto, emendas individuais, emendas discricionárias e ministérios de aliados: nada. Os intervalos são estreitos para as emendas (por exemplo, 10% a mais de emendas individuais pagas no mês vem com −0,05 p.p. de apoio, com IC de cerca de ±0,1 p.p.): não é falta de precisão, é ausência de relação mês a mês.

O número de ministérios é a exceção: −2,15 p.p. de apoio por pasta a mais, no mesmo governo. Antes de acreditar, pergunte **de onde vem a variação**. Com efeito fixo de deputado × governo, o coeficiente só pode vir de mudanças **dentro** de cada governo. Elas são 12 em 20 anos:

| Mês | Governo | Ministérios |
|---|---|---|
| 05/2007, 06/2007 | Lula 2 | 35 → 36 → 37 |
| 03/2011, 04/2013 | Dilma 1 | 37 → 38 → 39 |
| 10/2015 | Dilma 2 | 39 → 34 (reforma em plena crise) |
| 08/2016, 10/2017, 02/2018 | Temer | 31 → 30 → 28 → 29 |
| 06/2020, 03/2021, 08/2021 | Bolsonaro | 22 → 23 → 22 → 23 |
| 09/2023 | Lula 3 | 37 → 38 |

Doze eventos, vários coincidindo com outras coisas (a pasta nova de abril de 2013 veio dois meses antes das manifestações de junho; o corte de Temer em outubro de 2017 caiu entre as duas denúncias). E dentro de cada governo o apoio da base tende a cair com o tempo. Quando damos a cada governo sua própria **tendência linear** (uma reta própria de queda ou subida do apoio ao longo do mandato), o coeficiente cai pela metade (−6,86 por DP) e o intervalo passa a incluir o zero. Conclusão: com poucos eventos, um coeficiente "significativo" pode ser coincidência de calendário. É um candidato para um desenho melhor (seção 10), não um achado.

Com todos juntos, ministérios de aliados ganham sinal positivo (+3,79, p = 0,09): com o total de pastas fixo, trocar um ministro sem partido por um aliado iria na direção de "pasta compra apoio". Com tendência por governo, cai para +0,72 e some.

## 8. Quem vem antes? Defasagens, placebos e a oposição

**Defasagens e placebo.** Se o custo compra apoio, o custo de **antes** deveria prever o apoio de **hoje**. E o custo de **depois** não pode causar o voto de hoje: se ele também "explica" o apoio, é sinal de causalidade reversa ou de algo que move os dois. Esse teste com o futuro é um **placebo**.

![Defasagens e placebos](resultados/fig3_antes_e_depois.png)

| Custo de... | Coeficiente | p | Com tendência por governo | p |
|---|---|---|---|---|
| 6 meses depois (placebo) | −2,39 | 0,055 | −1,45 | 0,21 |
| 1 mês depois (placebo) | 0,73 | 0,47 | 2,10 | 0,033 |
| mesmo mês | −1,52 | 0,22 | 0,28 | 0,84 |
| 1 mês antes | −2,85 | 0,007 | −1,33 | 0,19 |
| 3 meses antes | −1,59 | 0,042 | −0,97 | 0,22 |

O custo do mês anterior vem com **menos** apoio (−2,85 p.p.), não mais. Mas o custo de 6 meses **depois** também (−2,39). O voto de hoje não pode ser causado pelo gasto de daqui a seis meses: o que liga os dois é o **calendário**, porque dentro de cada mandato o custo tende a subir e o apoio a cair. Com a tendência de cada governo, os dois somem. Sobra um coeficiente abaixo de 5%, o do custo do **mês seguinte** (+2,10): leria-se como "o governo paga depois de um mês de boa votação" (recompensa, não compra). Mas são 18 regressões, e com 18 testes um ou dois abaixo de 5% aparecem por puro acaso. É uma pista para testar com os pagamentos por deputado e por dia da pasta 01, não um achado.

**O custo reage ao apoio?** Invertendo a pergunta na série agregada: a variação do ICG nos 3 meses seguintes, contra o apoio médio da base nos 3 meses anteriores (dentro do governo, EP de Newey-West). O coeficiente é −0,26 DP de ICG por 10 p.p. de apoio (p = 0,11): depois de meses em que a base votou **menos** com o governo, o custo tende a **subir**. É o que a história do "sintoma" prevê, mas o indício é fraco.

**Base contra oposição no mesmo mês.** O apoio de um mês depende de **quais** votações o governo levou ao Plenário: num mês de votações fáceis todo mundo apoia. Para tirar isso, comparamos a base com a oposição **no mesmo mês**, com um **efeito fixo de mês** (uma constante para cada um dos meses, que absorve tudo o que é comum a todos os deputados naquele mês, inclusive a agenda). A pergunta vira: no mês mais caro, a **distância** entre base e oposição aumenta?

| Modelo | ICG ajustado × base | ICG de coalizão × base |
|---|---|---|
| EF de deputado e de mês | +2,32 (p = 0,050) | +2,89 (p = 0,037) |
| + distância base-oposição própria de cada governo | −1,56 (p = 0,18) | −1,09 (p = 0,45) |

A primeira linha parece dizer que, nos meses caros, a base se descola da oposição. Mas é de novo a comparação entre governos: Lula 2, caro, tem a maior distância (32,6 p.p., seção 2) e Bolsonaro, o mais barato, a menor (18,7 p.p.). Quando cada governo tem a sua distância média, sobra a variação de mês a mês, e ela não tem sinal claro. A mesma armadilha da seção 3, agora escondida dentro de uma interação.

## 9. Empenho, pagamento e andamento, no tempo da votação

Duas objeções ao que foi feito até aqui:

1. **A negociação aparece antes do pagamento.** A despesa pública passa por três etapas: o **empenho** (o governo reserva o dinheiro para aquela emenda e se compromete a gastá-lo), a **liquidação** (confirma que o serviço ou a obra foi entregue) e o **pagamento** (o dinheiro sai). O ICG usa o valor **pago**. Mas o governo pode empenhar a emenda do aliado antes da votação e pagar meses depois. Qualquer uma das etapas mostra que a emenda **andou**, e o andamento já é sinal de que o governo quer negociar.
2. **O efeito pode cair em outro mês.** O governo pode empenhar antes da votação (**compra**) ou pagar depois dela, a quem votou com ele (**prêmio**). Um mês de calendário corta esse movimento ao meio.

Continuamos no **custo nacional** (o total do país, igual para todos os deputados), agora com três medidas das emendas individuais (RP-6), tiradas do gold do `emendas-parlamentares` pela data de cada evento ([`resultados/tab5_empenho_pagamento.md`](resultados/tab5_empenho_pagamento.md)):

- **empenho**: valor reservado, na data da nota de empenho;
- **pagamento**: valor pago, na data do primeiro pagamento (na saúde fundo a fundo, a do depósito do FNS);
- **andamento**: valor das emendas que tiveram **empenho ou pagamento** no período. Uma emenda empenhada e paga no mesmo período conta uma vez só.

A liquidação não tem data no gold; só o Portal da Transparência (documento por documento) teria. O período é 2016-2026: em 2014-2015 o gold só tem parte dos empenhos.

![Empenho, pagamento e andamento por mês](resultados/fig4_fluxo_mensal.png)

Por ano, em R$ bilhões: em 2024, por exemplo, o país empenhou 25,1, pagou 22,2 e movimentou (andamento) 27,3. O andamento é maior que cada etapa e menor que a soma, porque boa parte do que foi empenhado no ano também foi pago no ano. Mês a mês, empenho e pagamento não andam juntos (correlação de 0,67 entre os logs): o empenho vem, na mediana, uns 4 meses antes do primeiro pagamento, e se concentra em maio-junho e dezembro.

**Teste A: o mesmo painel deputado × mês do passo 2**, de 2016 a 2026 (18.707 deputado-meses da base):

| Medida (log, em DP) | Coeficiente | IC 95% |
|---|---|---|
| empenho | 0,58 | −1,4 a 2,6 |
| pagamento | −0,69 | −2,9 a 1,5 |
| andamento | −0,04 | −1,9 a 1,8 |
| empenho e pagamento juntos | 1,12 e −1,09 | ambos incluem zero |

Nenhuma das três medidas se relaciona com o apoio da base no mesmo mês.

**Teste B: o tempo da votação, não o do calendário.** Mudamos a unidade para **deputado × votação** (362.850 votos de deputados da base em 2.458 votações de 2016 a 2026). Para cada votação, medimos o que andou **no país** nos 30 dias **antes** dela e nos 30 dias **depois**, e pomos as duas janelas juntas na regressão. O resultado é a chance (em p.p.) de o deputado votar com o governo. Efeitos fixos: deputado × governo, **ano** (a cota muda muito de um ano para outro; em 2023 dobrou) e mês do ano (a sazonalidade do empenho). Sobra só o empenho ou pagamento **acima ou abaixo do normal para aquela época daquele ano**.

| Medida | 30 dias ANTES (compra) | 30 dias DEPOIS (prêmio) |
|---|---|---|
| empenho | −1,97 (IC −4,6 a 0,7) | 0,83 (IC −1,2 a 2,9) |
| pagamento | −1,07 (IC −3,0 a 0,8) | −0,73 (IC −2,6 a 1,2) |
| andamento | −1,59 (IC −3,7 a 0,6) | 0,07 (IC −1,8 a 1,9) |

Nem compra nem prêmio: nenhum coeficiente é distinguível de zero, e os do "antes" são todos negativos.

**Só nas votações apertadas** (margem menor que 10% do quórum exigido; 120 votações em 58 meses), onde cada voto pesa e a negociação deveria aparecer mais:

| Medida | 30 dias ANTES | 30 dias DEPOIS |
|---|---|---|
| empenho | −0,35 (p = 0,84) | **−4,82** (p < 0,001) |
| pagamento | −0,53 (p = 0,67) | **−3,44** (p = 0,004) |
| andamento | −0,26 (p = 0,87) | **−5,43** (p < 0,001) |

O "antes" continua nulo. O "depois" sai **negativo** e grande, nas três medidas, e resiste a tirar qualquer um dos governos (fica entre −4,1 e −7,0 p.p.). Como ler: nas votações apertadas em que a base foi **menos** fiel, o país movimentou **mais** emendas que o normal nos 30 dias seguintes. É o contrário de prêmio a quem apoiou. Combina com o governo **reagindo** a uma votação difícil, para preparar a próxima: a história do "sintoma" da seção 1, agora no tempo certo. Três cuidados: são só 120 votações em 58 meses; votações apertadas vêm em sequência, então a janela "depois" de uma é a "antes" da seguinte; e este é um entre muitos testes do passo, o que pede confirmação antes de virar achado.

## 10. O que fica de pé, e o que não dá para dizer

**Fica de pé:**

1. **Entre governos**, custo e fidelidade da base andam em sentidos **opostos** (correlação de −0,63). Os dois mais caros no ICG ajustado (Lula 3 e Dilma 1) tiveram bases menos fiéis (83-85%); os dois mais baratos (Bolsonaro e Temer), as mais fiéis (93-94%).
2. **Dentro do governo, mês a mês**, não há sinal de que custo maior venha com apoio maior. O intervalo descarta efeitos positivos acima de ~1 p.p. por DP de custo. Vale para o índice e para cada componente, inclusive as emendas discricionárias e os ministérios de aliados.
3. Os poucos coeficientes "significativos" (ministérios, defasagens, interação com a base) somem quando se controla a tendência de cada governo ou a diferença entre governos.
4. Medir as emendas pelo **empenho**, pelo **pagamento** ou pelo **andamento** (qualquer um dos dois) não muda isso, nem no mês nem nas janelas de 30 dias antes e depois de cada votação. A exceção são as votações apertadas: **depois** delas, quando a base falhou, mais emendas andam. É o indício mais forte, até aqui, de que o custo responde ao apoio, e não o contrário.

**Não dá para dizer:**

- **Que o custo não importa.** O desenho mede a resposta **mês a mês** a variações **agregadas** de custo. O custo pode importar na formação da coalizão (quem entra, com quantas pastas), que o efeito fixo de deputado × governo absorve por construção. E pode importar no nível do deputado (quem recebe a emenda), que o ICG nacional não vê.
- **Que o custo piora o apoio.** A relação negativa entre governos é compatível com a história do sintoma (governo com base difícil paga mais), e as seções 8 e 9 dão indícios nessa direção (fraco no mês; mais forte depois das votações apertadas). Não há variação "como se sorteada" no custo para separar as duas direções.
- **Nada sobre a impositividade** em si: aqui não há antes e depois da regra (ver [`../02-inferencia-cap-04/METODOS.md`](../02-inferencia-cap-04/METODOS.md)).

**Ligação com as hipóteses do mestrado.** Para a hipótese C (outras moedas ganharam peso), o resultado é que nenhuma das moedas agregadas, nem as discricionárias, se move junto com o apoio mês a mês. Isso empurra a pergunta para o nível em que a moeda chega ao deputado: o partido dele ganhou pasta? Ele recebeu RP-8/RP-9? Ele foi pago antes dos outros?

**Desenhos melhores, como próximo passo:**

- **Entrada do partido no ministério como evento, no nível do deputado.** Quando o partido de um deputado ganha uma pasta (PP e Republicanos em set/2023, o centrão em 2020-21 com Bolsonaro, o PMDB na reforma de out/2015), o apoio **desse deputado** muda, em comparação com deputados de partidos que não ganharam nada no mesmo mês? Aqui o tratamento varia entre deputados no mesmo mês, e o efeito fixo de mês tira a agenda. É um estudo de evento / diferenças em diferenças (cap. 13).
- **Votações apertadas como eventos**, com o custo nacional diário (empenho, pagamento, andamento) nos dias antes e depois de cada uma: um estudo de evento que confirme ou derrube o resultado da seção 9.
- **Liquidação com data**, coletada no Portal da Transparência, como quarta etapa.

## 11. Exercícios

1. Em `00_montar_painel.py`, mude `MIN_VOTOS_MES` de 5 para 10. Quantos deputado-meses saem? O coeficiente principal muda?
2. Em `02_painel_efeitos_fixos.py`, troque o efeito fixo de deputado × governo por um de **partido** × governo. O que a especificação passa a comparar? O coeficiente muda?
3. Rode a especificação (4) só para Lula 3 (filtre `b[b.governo == "Lula 3"]`). Quantos meses sobram? O que acontece com o IC? Por quê?
4. Na seção 6, por que o EP agrupado só por deputado (0,16) é igual ao homocedástico, enquanto o agrupado por mês é 8 vezes maior? Dica: pense em que nível os resíduos estão correlacionados.
5. Refaça a figura de defasagens com o ICG de coalizão em vez do ajustado.
6. (Desafio, cap. 13) Monte o estudo de evento da seção 10 para a entrada de PP e Republicanos no governo Lula 3 (set/2023): deputados desses dois partidos contra os de partidos que já estavam na base, 6 meses antes e 6 depois.
7. Em `05_empenho_pagamento_andamento.py`, mude `JANELA` de 30 para 15 e para 60 dias. O resultado das votações apertadas resiste?

## 12. Glossário

- **Andamento:** aqui, o valor das emendas que tiveram empenho ou pagamento no período.
- **Empenho:** primeira etapa da despesa pública: o governo reserva o dinheiro para um gasto específico.
- **Liquidação:** segunda etapa: o governo confirma que o bem ou serviço foi entregue.

- **Apoio (taxa de):** % das votações nominais do mês em que o deputado votou como o governo orientou.
- **Base:** deputados de partidos com ministério (gabinetes do Ipea) na maior parte do mês.
- **Causalidade reversa:** quando o "efeito" (apoio) também causa a "causa" (custo).
- **Desvio-padrão (DP):** quanto uma observação típica se afasta da média, na unidade da variável.
- **Efeito fixo (EF):** uma constante própria de cada grupo (deputado, governo, mês). Estimar com EF é comparar observações só dentro de cada grupo.
- **Erro-padrão agrupado (cluster):** erro-padrão que admite que observações do mesmo grupo (mês, deputado) estão correlacionadas entre si.
- **Escore z:** (valor − média) / DP. Uma unidade = um desvio-padrão.
- **Intervalo de confiança de 95% (IC 95%):** coeficiente ± 1,96 × EP; a faixa de valores compatíveis com os dados.
- **Média móvel centrada:** a média de uma janela de meses em torno do mês de hoje, antes e depois dele.
- **Newey-West:** erro-padrão para séries no tempo que admite autocorrelação até um número de defasagens.
- **Painel:** dados que acompanham as mesmas unidades ao longo do tempo.
- **Placebo:** um teste em que o "efeito" não pode existir (o custo do futuro sobre o voto de hoje); se aparecer, algo está errado no desenho.
- **Ponto percentual (p.p.):** a diferença entre duas porcentagens (de 85% para 87% são 2 p.p.).
- **Primeiras diferenças:** a variação de um período para o seguinte (x_t − x_{t−1}).
- **Regressão espúria:** relação forte e "significativa" entre duas séries que só compartilham tendência.
- **Tendência por governo:** uma reta própria de cada mandato, que captura o apoio subindo ou caindo ao longo do tempo dentro dele.
- **Valor-p:** a probabilidade de observar um coeficiente tão longe de zero se o verdadeiro fosse zero.
