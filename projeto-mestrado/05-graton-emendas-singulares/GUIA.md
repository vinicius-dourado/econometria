# O governo paga mais a quem vota com ele? Um guia de seleção amostral e de antes e depois

Este guia refaz, com dados públicos, o artigo de Graton, Bonacim e Sakurai (2020) e depois usa o mesmo método para perguntar se a **impositividade** (a regra que tornou obrigatória a execução das emendas individuais, a partir de 2014) mudou alguma coisa.

Pré-requisitos: capítulos 2 a 4 do Wooldridge (regressão e testes). O caminho passa por três ideias novas: **probit** e **modelo de Heckman** (cap. 17) e **efeitos aleatórios** (cap. 14). Todos os números saem dos scripts de `codigo/`, e a saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Sumário

1. [A pergunta e o problema dos dados](#1-a-pergunta-e-o-problema-dos-dados)
2. [Primeiro estágio: quem faz emenda singular?](#2-primeiro-estágio-quem-faz-emenda-singular)
3. [A razão de Mills: a correção de Heckman](#3-a-razão-de-mills-a-correção-de-heckman)
4. [Segundo estágio: votar com o governo rende?](#4-segundo-estágio-votar-com-o-governo-rende)
5. [Um cuidado com a "proporção liquidada"](#5-um-cuidado-com-a-proporção-liquidada)
6. [A armadilha do liquidado](#6-a-armadilha-do-liquidado)
7. [Antes e depois da regra](#7-antes-e-depois-da-regra)
8. [A suposição por trás da comparação](#8-a-suposição-por-trás-da-comparação)
9. [O que dá e o que não dá para dizer](#9-o-que-dá-e-o-que-não-dá-para-dizer)
10. [Exercícios](#10-exercícios)
11. [Glossário](#11-glossário)

---

## 1. A pergunta e o problema dos dados

Uma **emenda individual** é um pedaço do orçamento que um deputado destina, por exemplo, a uma creche em Resende. Até 2013 o governo podia executar ou não. A suspeita é que ele usava isso como moeda: executa a emenda de quem vota com ele.

Para testar, precisamos saber quanto de cada emenda foi executado. O dado não existe antes de 2015: o sistema do governo registra a execução da **linha do orçamento**, e várias emendas podem cair na mesma linha. Se dez deputados puseram dinheiro em "saúde no estado de Goiás", não há como saber de quem foi o real que saiu.

A saída do artigo é olhar só as **emendas singulares**, as que estão sozinhas na sua linha. Nelas, a execução da linha é a execução da emenda.

| | Artigo | Aqui |
|---|---|---|
| Emendas de 2003 a 2006 | 33.833 | 34.060 |
| Emendas de 2007 a 2010 | 38.310 | 38.412 |
| Emendas de 2011 a 2014 | 42.754 | 43.353 |
| Emendas de 2015 a 2017 | 27.413 | 27.713 |

Os totais ficam a no máximo 1,4% dos do artigo. Isso é um bom sinal: partimos quase da mesma lista, vinda de outra fonte.

**O problema novo.** Ficar só com as singulares é escolher uma parte dos dados, e essa parte não é um sorteio. É como medir a altura dos brasileiros só com jogadores de basquete. Isso se chama **viés de seleção amostral**.

## 2. Primeiro estágio: quem faz emenda singular?

Heckman propôs começar modelando a própria escolha. A variável a explicar vale 1 se a emenda é singular e 0 se não é. Para uma resposta desse tipo usamos o **probit**, uma regressão que devolve probabilidades sempre entre 0 e 1.

O coeficiente do probit não se lê direto em pontos percentuais. Só o sinal e o tamanho relativo têm leitura imediata. Por isso calculamos também o efeito médio sobre a probabilidade.

| Emenda destinada a um município | 2003-2006 | 2007-2010 | 2011-2014 | 2015-2017 |
|---|---|---|---|---|
| Coeficiente no artigo | 1,823 | 1,683 | 1,535 | 1,791 |
| Nosso coeficiente | 1,758 | 1,561 | 1,516 | 1,636 |
| Efeito na probabilidade de ser singular | +57,1 p.p. | +54,6 p.p. | +51,5 p.p. | +53,6 p.p. |

**Como ler:** entre 2003 e 2006, uma emenda para um município específico tinha 57,1 **pontos percentuais** (p.p., a diferença entre duas porcentagens) a mais de chance de ser singular do que outra igual em área, estado e ministério, mas sem município definido. Faz sentido: "creche em Resende" quase ninguém mais propõe; "saúde em Goiás", muita gente.

Emendas de saúde e urbanismo têm coeficiente negativo, como no artigo: são áreas em que muitos deputados usam a mesma linha. A tabela completa está em [`tab2_probit.md`](resultados/tab2_probit.md).

## 3. A razão de Mills: a correção de Heckman

O probit dá a cada emenda uma probabilidade de ser singular. O artigo tira a média das emendas de cada deputado no ano e a transforma num número, a **razão inversa de Mills**. Ela é alta quando a chance de ser singular era baixa. Ou seja, mede o quanto aquele deputado é uma "surpresa" dentro da amostra.

Colocar esse número na regressão principal faz o papel de uma variável omitida: ele controla o que há de diferente em quem entrou na amostra. Se o coeficiente dele for zero, a seleção não atrapalhava.

Aqui ele é −0,977 (p < 0,001); no artigo, −0,538 (p < 0,001). O **p-valor** é a chance de ver um número tão longe de zero por puro acaso se o verdadeiro fosse zero. Menor que 0,001 é muito improvável, então a seleção importa. O sinal negativo diz que deputados com perfil pouco "singular" têm menos valor liquidado do que o resto do modelo prevê.

**Um limite desta correção:** ela funciona melhor quando alguma variável afeta a chance de entrar na amostra e não afeta o resultado. Aqui quase tudo do primeiro estágio reaparece no segundo, em forma de proporção. A correção depende, então, bastante da forma matemática do probit.

## 4. Segundo estágio: votar com o governo rende?

Agora cada observação é um **deputado em um ano**. O resultado é o logaritmo natural do valor liquidado das emendas singulares dele. Com o logaritmo, um coeficiente vira, aproximadamente, uma variação em porcentagem.

A variável principal é a proporção de votos com o governo **no ano anterior**. Usar o ano anterior põe o voto antes da execução.

| Variável | Artigo | Aqui | Leitura do nosso número |
|---|---|---|---|
| Votos com o governo (0 a 1) | 0,268 (p = 0,088) | 0,175 (p = 0,079) | 10 p.p. a mais de votos com o governo: cerca de 1,8% a mais de valor. No artigo, 2,7%. |
| Partido de esquerda | 0,203 (p < 0,001) | 0,155 (p < 0,001) | cerca de 17% a mais que os outros partidos (e elevado a 0,155, menos 1) |
| Partido da coligação | −0,160 (p < 0,001) | 0,076 (p = 0,485) | não se distingue de zero; **o resultado do artigo não se repete** |
| Proporção para municípios (0 a 1) | 0,538 (p < 0,001) | 0,652 (p < 0,001) | 10 p.p. a mais de emendas para municípios: cerca de 6,5% a mais |

O modelo usa **efeitos aleatórios**: ele reconhece que o mesmo deputado aparece em vários anos e que cada um tem um nível próprio. A alternativa são os **efeitos fixos**, que comparam o deputado só com ele mesmo. O **teste de Hausman** pergunta se as duas dão a mesma resposta. No artigo, sim (p = 0,51). Aqui, não (p < 0,001), o que recomenda os efeitos fixos. Com eles, o coeficiente dos votos quase não muda (0,182), mas a incerteza aumenta (p = 0,152).

**Resumo da réplica:** o sinal e o tamanho do efeito dos votos batem. A evidência é fraca nos dois casos: um p-valor de 0,08 passa no critério de 10%, e não no de 5%.

## 5. Um cuidado com a "proporção liquidada"

O artigo inclui como controle a proporção do valor das emendas que foi liquidada. Mas o resultado já contém essa proporção:

> valor liquidado = valor das emendas × proporção liquidada

Ao manter a proporção fixa, sobra para as outras variáveis explicar principalmente o **tamanho** das emendas singulares, e não se elas foram executadas. É um exemplo do problema de "controlar demais" (Wooldridge, cap. 6).

O que acontece sem esse controle:

- **Com o logaritmo do valor:** o coeficiente dos votos sobe de 0,175 para 0,423 (p < 0,001). Dez p.p. a mais de votos com o governo vão com cerca de 4,2% a mais de valor.
- **Com a própria proporção liquidada como resultado:** o coeficiente é 0,193 (p < 0,001). Dez p.p. a mais de votos com o governo vão com 1,9 p.p. a mais do valor aprovado executado.

Ou seja, a relação entre voto e execução é mais forte do que a tabela principal do artigo sugere.

## 6. A armadilha do liquidado

A despesa pública tem três passos: **empenhar** (reservar o dinheiro), **liquidar** (atestar que o serviço foi entregue) e **pagar**.

Somando as linhas exatas de cada ano, esta é a razão entre liquidado e empenhado:

| | 2002 a 2014 | 2015 | 2016 | 2017 |
|---|---|---|---|---|
| Liquidado ÷ empenhado | 100% | 2% | 19% | 11% |

Até 2014, os dois são iguais em todos os anos. Obras não ficam todas prontas em 31 de dezembro, então isso é registro contábil: no fechamento do ano, o que estava empenhado e não entregue era contado como liquidado. Em 2015 essa prática sai dos dados. A explicação provável é a troca do plano de contas do governo federal nesse ano, mas isso é uma suposição nossa e não foi conferida em documento.

**Consequência:** nestas bases, até 2014 a variável do artigo mede empenho. E quem comparar o liquidado antes e depois de 2015 verá uma queda enorme que não aconteceu. Para o antes e depois, usamos o **empenhado** e o **pago até o ano seguinte**. O segundo soma os **restos a pagar**, aquilo que é empenhado num ano e pago no outro.

## 7. Antes e depois da regra

### O nível de execução

![Execução por ano](resultados/fig1_execucao.png)

Na média dos anos, o empenhado passou de 57,4% para 65,1% do valor aprovado: +7,7 p.p. O p-valor é 0,367, porque os anos variam muito entre si (30,9% em 2015, 84,0% em 2019). **Não dá para afirmar que o nível subiu com a regra.** De 2016 em diante a média é maior, 73,3%.

O p-valor aqui compara anos, e não deputados. A regra muda por ano. Contar 7 mil deputado-anos como se fossem 7 mil testes da regra daria uma certeza falsa.

### Quem recebe

![Prêmio político por ano](resultados/fig2_premio.png)

Aqui a mudança é grande. Para cada ano calculamos duas diferenças no percentual empenhado.

| Diferença no empenhado | Antes de 2014 | De 2014 em diante | Mudança |
|---|---|---|---|
| Quem votou sempre com o governo menos quem nunca votou | 36,0 p.p. | 5,4 p.p. | −30,7 p.p. (p < 0,001) |
| Partido da coligação menos os demais (até 2018) | 11,8 p.p. | −1,1 p.p. | −12,9 p.p. (p < 0,001) |

**Como ler a primeira linha:** "sempre" contra "nunca" é um extremo. Na prática, um deputado com 10 p.p. a mais de votos com o governo tinha cerca de 3,6 p.p. a mais de empenho antes, e tem 0,5 p.p. depois.

No **pago até o ano seguinte**, o prêmio por votos cai de 19,9 para 1,5 p.p. (p = 0,004), e o da coligação, de 6,3 para 1,1 p.p. (p = 0,006).

### Três testes para tentar derrubar esse resultado

**1. E se forem só deputados diferentes?** Com efeitos fixos, cada deputado é comparado com ele mesmo. O prêmio por votos era 21,7 p.p. e cai 15,3 (p = 0,017). O da coligação era 4,6 e cai 7,5 (p = 0,005). Os números são menores, e a direção é a mesma. No pago, a queda do prêmio por votos fica no limite (−11,2 p.p., p = 0,060) e a da coligação não se distingue de zero (−1,4 p.p., p = 0,563).

**2. E se já estivesse caindo antes?** O prêmio por votos vem encolhendo desde 2010. Prolongando a tendência até 2013, o esperado para 2014 seria 30,7 p.p., e o observado foi −0,5. O salto estimado é de −27,9 p.p. (p = 0,047); na coligação, −12,5 p.p. (p = 0,024). No pago, porém, o salto não se separa da tendência (p = 0,495 e p = 0,102). A evidência forte é a do empenho, que é justamente o que a regra obriga.

**3. E se for efeito de olhar só as singulares?** De 2015 em diante dá para usar todas as emendas, por outra fonte (o SIGA). O prêmio por votos fica entre 3,6 e 6,5 p.p. por ano, e o da coligação, entre 0,3 e 1,5. Pequeno também.

## 8. A suposição por trás da comparação

A comparação supõe que a escolha entre emenda singular e plural não mudou com a regra. Isso dá para examinar.

- **A parcela singular caiu muito:** de 76,8% das emendas dos deputados em 2002 para 37,2% em 2013 e 26,1% em 2020.
- **Mas a queda é antiga:** cerca de 3,8 p.p. por ano até 2013. Em 2014 não há salto além da tendência (+5,1 p.p., p = 0,359).
- **Parte da queda é de composição:** há menos emendas para município e mais para linhas estaduais. Mantendo fixos município, área e estado, a parcela singular vai de 76,8% para 61,5% em 2013 e fica em torno de 61% a 66% depois.

Então a suposição se sustenta **no ponto que importa**: nada se quebrou em 2014. O que não se sustenta é tratar as singulares de 2004 e as de 2018 como o mesmo tipo de emenda.

As singulares também não representam as demais em **nível**. Em 2016, 71,8% do valor delas foi empenhado, contra 81,4% das plurais. A diferença diminui com o tempo (2,7 p.p. em 2025). As séries deste guia descrevem as singulares, e não todas as emendas.

## 9. O que dá e o que não dá para dizer

**Dá para dizer:**

- Antes de 2014, as emendas singulares de quem votava com o governo e de partidos da coligação eram mais empenhadas.
- De 2014 em diante, essa vantagem quase desaparece no empenho, e a mudança coincide com o ano da regra.

**Não dá para dizer:**

- Que a regra **causou** a mudança. Todos os deputados foram atingidos ao mesmo tempo, então falta um grupo de comparação. No mesmo período houve recessão, impeachment e troca de coalizão.
- Que a barganha acabou. Ela pode ter ido para outras moedas (ministérios, emendas de relator e de comissão) ou para o **momento** do pagamento.
- Nada sobre a coligação em 2019 e 2020: o governo tinha quase só ministros sem partido.

**Como chegar lá:** o [DESENHO_CAUSAL.md](DESENHO_CAUSAL.md) propõe um desenho para cada uma das duas primeiras afirmações, com pilotos. Um deles é um alerta: seguindo os mesmos deputados quando o partido entra ou sai da coligação, a queda do prêmio de empenho não aparece com clareza (−2,0 p.p., p = 0,548).

## 10. Exercícios

1. Na Tabela 3, compare a coluna 1 (todas as singulares) com a 2 (linhas exatas). Por que o coeficiente da proporção liquidada cai de 1,377 para 0,017? *Dica: o que acontece com a proporção quando a linha tem dinheiro que não é da emenda?*
2. O coeficiente da esquerda é 0,155. Calcule a diferença em porcentagem pela conta exata e pela aproximada. Quando as duas se afastam?
3. Com `insumos/painel_deputado_ano.csv`, refaça a segunda figura para o pago até o ano seguinte. A mudança é tão nítida?
4. Mude o corte de 2014 para 2010, usando só os dados até 2013. Aparece um "efeito"? O que isso ensina sobre antes e depois?
5. Que grupo poderia servir de comparação para a regra de 2014? Pense em algo que passou pelos mesmos anos e não foi atingido por ela.

## 11. Glossário

- **Coligação:** aqui, os partidos com ministro em pelo menos metade dos meses do ano.
- **Efeitos fixos e aleatórios:** duas formas de tratar o que cada deputado tem de próprio. Os fixos comparam cada um consigo mesmo; os aleatórios misturam essa comparação com a que há entre deputados.
- **Emenda singular:** emenda individual sozinha na sua linha do orçamento. As outras são plurais.
- **Empenhado, liquidado, pago:** reservado, entregue e conferido, dinheiro na conta.
- **Impositividade:** execução obrigatória das emendas individuais, na lei de diretrizes de 2014 e, desde 2015, na Constituição (EC 86).
- **Linha exata:** linha em que a emenda é pelo menos 99% da dotação.
- **Prêmio político:** diferença de execução ligada a votar com o governo ou ser de partido da coligação.
- **Probit:** regressão para respostas do tipo sim ou não.
- **Razão inversa de Mills:** número que resume o quanto a presença na amostra era improvável; corrige a seleção no modelo de Heckman.
- **Restos a pagar:** despesa empenhada num ano e paga em outro.
