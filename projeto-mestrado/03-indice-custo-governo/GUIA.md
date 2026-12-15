# Como se constrói um índice: o Custo de Governo de Bertholini e Pereira, passo a passo

Este guia refaz, do zero, o **Índice de Custo de Governo (ICG)** de Bertholini e Pereira (2017), publicado na *Revista de Administração Pública*. É um exercício diferente dos anteriores do laboratório: não há regressão. O assunto é **como juntar várias variáveis num número só**, e o que pode dar errado no caminho. Isso importa para o mestrado porque o ICG é a medida mais citada de "quanto o presidente paga para governar", e a pergunta da pesquisa (a impositividade das emendas mudou a gestão da coalizão?) passa por ele.

Cada número que aparece aqui vem dos scripts da pasta (`codigo/`); a saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Sumário

1. [A ideia do índice](#1-a-ideia-do-índice)
2. [Os dados: de onde vem cada componente](#2-os-dados-de-onde-vem-cada-componente)
3. [Passo a passo do cálculo](#3-passo-a-passo-do-cálculo)
4. [A réplica: batemos com o artigo?](#4-a-réplica-batemos-com-o-artigo)
5. [Três problemas nos dados dos autores](#5-três-problemas-nos-dados-dos-autores)
6. [Estender a série até 2026](#6-estender-a-série-até-2026)
7. [O índice sem emendas](#7-o-índice-sem-emendas)
8. [Lendo os resultados](#8-lendo-os-resultados)
9. [O que o ICG não diz](#9-o-que-o-icg-não-diz)
10. [Exercícios](#10-exercícios)
11. [Glossário](#11-glossário)

---

## 1. A ideia do índice

No presidencialismo de coalizão, o presidente raramente tem maioria sozinho no Congresso. Para aprovar o que quer, ele **paga** aos partidos aliados com coisas que controla. Bertholini e Pereira escolhem três moedas que dá para medir mês a mês:

| Moeda | Variável | Por que mede custo |
|---|---|---|
| Pastas | número de ministérios (e secretarias e órgãos com status de ministério) | mais ministérios = mais cargos para distribuir aos aliados |
| Orçamento das pastas | gasto total dos ministérios | ministério com mais dinheiro vale mais para quem o ocupa |
| Emendas | emendas individuais dos parlamentares executadas | o governo libera a emenda do deputado aliado |

O problema: as três estão em **unidades diferentes** (pastas, reais, reais) e em escalas muito diferentes (dezenas de pastas, centenas de bilhões de reais, alguns bilhões de reais). Não dá para somar. O índice resolve isso em quatro passos: põe as três na mesma régua, decide quanto cada uma pesa, soma, e leva o resultado para uma escala de 0 a 100.

## 2. Os dados: de onde vem cada componente

O artigo da RAP não publicou os dados. Mas os mesmos autores publicaram, junto com um artigo de 2022 na *Government and Opposition* (Pereira, Bertholini e Melo), um **pacote de replicação** no Harvard Dataverse: uma planilha com mais de 800 variáveis mensais de 1988 a 2017 e os escores do ICG de 1995 a 2016. É a base que os autores mantêm desde a RAP. Usamos três colunas dela:

- `cabinet_size`: número de ministérios + secretarias e órgãos com status de ministério;
- `tot_expen`: despesa **liquidada** (a etapa em que o governo reconhece que o serviço foi entregue e a dívida existe) somada de todos os ministérios, em reais de 2014;
- `tot_amen`: emendas individuais executadas no mês, em reais de 2014.

**Unidades.** "Reais de 2014" quer dizer que todos os valores foram corrigidos pela inflação para o poder de compra de 2014. Sem isso, R$ 1 bi em 1995 e R$ 1 bi em 2013 pareceriam iguais, mas o de 1995 comprava umas três vezes mais.

## 3. Passo a passo do cálculo

### 3.1 Logaritmo do gasto e das emendas

O artigo usa o **logaritmo natural** dos dois valores em reais. Por quê? Gastos crescem de forma multiplicativa (5% ao ano, não R$ 5 bi ao ano). No log, uma diferença de 0,1 é sempre "uns 10% a mais", não importa se a base é R$ 1 bi ou R$ 100 bi (é a leitura de log que você viu no cap. 2 do Wooldridge, seção 2.4). No nosso período, a média do log do gasto mensal é 24,65 (e^24,65 ≈ R$ 50 bi por mês) e a das emendas é 20,32 (≈ R$ 670 mi por mês, mas esse número está contaminado pelo erro da seção 5).

### 3.2 Padronizar: todos na mesma régua

Padronizar é subtrair a média e dividir pelo desvio-padrão: **z = (x − média) / dp**. Depois disso, cada variável tem média 0 e desvio-padrão 1, e a unidade passa a ser "desvios-padrão". Exemplo com os ministérios de 1995-2013 (média 31,26; dp 5,96): um mês com 39 ministérios (Dilma, 2013) tem z = (39 − 31,26)/5,96 = **+1,3**, ou seja, 1,3 desvio-padrão acima da média do período. Um mês com 22 (FHC, 1995) tem z = **−1,55**.

Agora um z de +1 de ministérios e um z de +1 do gasto querem dizer a mesma coisa: "um desvio-padrão acima do normal do período". Dá para somar.

### 3.3 Quanto pesa cada componente: componentes principais

Somar os três z com peso igual seria uma escolha possível. O artigo usa **análise de componentes principais (ACP)**, que escolhe os pesos olhando como as variáveis andam juntas.

A intuição: imagine os 228 meses como pontos num espaço de três dimensões (z de ministérios, z de gasto, z de emendas). Se as três variáveis sobem e descem juntas, os pontos formam uma nuvem alongada, tipo um charuto. O **primeiro componente principal** é a direção do comprimento do charuto: a combinação das três variáveis que mais varia de um mês para outro. Os **pesos** (chamados *cargas*) dizem quanto cada variável entra nessa direção. A **variância explicada** diz quanto do vaivém total dos três cabe nessa única direção.

Matematicamente, as cargas são o autovetor do maior autovalor da matriz de correlação das três variáveis, e a variância explicada é esse autovalor dividido por 3 (a soma de todos). O `comum.py` faz isso em quatro linhas (`componente_principal`). Não precisa decorar a álgebra; precisa saber ler:

- carga positiva e grande: a variável empurra o índice para cima e anda junto com as outras;
- carga perto de zero: a variável quase não entra (anda sozinha);
- carga **negativa**: a variável entra ao contrário (mais dela = índice menor). Num índice de custo, isso é sinal de problema.

Na RAP as cargas são 0,619 (ministérios), 0,608 (gasto) e 0,497 (emendas), e o componente explica 70,8% da variância.

### 3.4 Somar, reescalar de 0 a 100 e suavizar

O índice bruto do mês é **0,619 × z_ministérios + 0,608 × z_gasto + 0,497 × z_emendas**. Ele tem média 0 e não tem um teto. Para ler melhor, o artigo leva o índice para 0 a 100: **(bruto − mínimo) / (máximo − mínimo) × 100**. O mês mais barato do período vira 0 e o mais caro vira 100. Um ICG de 76 quer dizer "76% do caminho entre o mês mais barato e o mais caro de 1995-2013". Não é uma porcentagem de nada em reais.

Atenção a um detalhe: o 0 e o 100 são o mínimo e o máximo do índice **mês a mês, antes de suavizar** (que tem picos em dezembro). Depois da suavização abaixo, o período 1995-2013 vai de 11,5 (jan/1995) a 78,6 (dez/2013).

Por último, o gasto público tem um pico todo dezembro (o governo corre para liquidar antes do fim do ano). O artigo suaviza o índice para tirar esse vaivém. Usamos a **média móvel centrada 2×12**, que é o filtro da função `decompose` do R usada no script dos autores: cada mês vira a média dos 6 meses antes, ele mesmo e os 6 depois (com meio peso nas pontas). É o mesmo filtro que o Wooldridge menciona para sazonalidade em séries temporais (cap. 10, seção 10.5).

## 4. A réplica: batemos com o artigo?

Rodando o passo 2 (`02_replica_rap.py`) com os dados dos autores, 1995-2013:

**Cargas e variância.** Estimamos 0,651 (ministérios), 0,603 (gasto) e **−0,462** (emendas), com 68,4% da variância explicada. Os **tamanhos** batem com a RAP (0,619; 0,608; 0,497; 70,8%), mas o **sinal** das emendas sai trocado. Leitura: com estes dados, mês com mais emenda puxaria o índice para baixo. A causa está na seção 5 (emendas infladas em 1999-2005). A explicação mais provável para o artigo trazer +0,497 é ter reportado o valor absoluto das cargas.

**Médias por mandato** (usando os pesos publicados, positivos):

| Mandato | Publicado na RAP | Réplica | Diferença |
|---|---|---|---|
| FHC 1 (1995-98) | 14,1 | 15,2 | +1,1 |
| FHC 2 (1999-2002) | 37,2 | 48,5 | +11,3 |
| Lula 1 (2003-06) | 63,3 | 59,5 | −3,8 |
| Lula 2 (2007-10) | 69,1 | 67,7 | −1,4 |
| Dilma 1 (2011-13) | 76,0 | 76,0 | 0,0 |

Leitura: três mandatos batem a menos de 1,5 ponto, Lula 1 fica 4 pontos abaixo e FHC 2 sobra 11 pontos. A ordem (FHC 1 < FHC 2 < Lula 1 < Lula 2 < Dilma 1) é a do artigo. A sobra de FHC 2 cai exatamente nos anos em que as emendas da planilha estão 1.000 vezes maiores que o normal: o índice sobe por causa de um erro, não de um custo. Sem emendas, FHC 2 dá 30,2: o 37,2 da RAP fica entre as duas versões.

**Contra a série de 2022.** Os autores também publicaram o ICG mês a mês, mas de outra safra (escala refeita com 1995-2016). As médias dela são bem mais altas (36,8 para FHC 1, 95,2 para Lula 2), porque o 0 e o 100 são outros meses. Mesmo assim, a nossa réplica tem correlação de 0,89 com ela, mês a mês ([fig. 1](resultados/fig1_replica.png)). Correlação alta e médias diferentes é o que se espera de duas versões do mesmo índice em escalas diferentes.

**Moral para quem replica:** uma réplica "quase" é informativa. Saber **onde** ela não bate (FHC 2) e **por quê** (um componente com erro de unidade) vale mais que acertar a segunda casa decimal.

## 5. Três problemas nos dados dos autores

O passo 1 (`01_dados_autores.py`) olha a planilha antes de calcular qualquer coisa. Sempre faça isso: some por ano e veja se os números fazem sentido.

1. **Emendas com unidade errada em 1999-2005.** Soma anual das emendas, em R$ bi de 2014: 1,8 (1997), 2,0 (1998), **1.025 (1999), 1.533 (2000), 1.651 (2001)**, 19 a 50 (2002-2005), e de volta a 1-2,5 (2006-2013). R$ 1,5 trilhão em emendas num ano é mais que o orçamento federal inteiro. Em log, esse salto vale umas 7 unidades, ou 2,6 desvios-padrão: basta para inverter o sinal da carga.
2. **Emendas não existem em 1995-1996.** A série começa em janeiro de 1997. Na réplica, esses meses ficam com z = 0 (na média), a escolha mais neutra.
3. **A Previdência some do gasto entre outubro de 2015 e 2016.** O gasto mensal médio cai de R$ 90 bi (jan-set/2015) para R$ 47 bi (out/2015 a dez/2016). A Previdência foi fundida ao Trabalho em outubro de 2015 e depois foi para a Fazenda e o INSS para o MDS; a planilha não acompanhou. Como as aposentadorias são o maior gasto da Esplanada, parte da queda do ICG de Dilma 2 e de Temer na série dos autores (Temer = 15,4 no artigo de 2022) é esse buraco.

## 6. Estender a série até 2026

O passo 3 (`03_componentes_publicos.py`) emenda a série dos autores com dados públicos. Emendar duas fontes é uma operação delicada; a regra aqui é: **usar a nova fonte só onde a antiga acaba ou quebra, e ajustar o nível nos meses em que as duas existem**.

- **Ministérios.** A planilha vai até setembro de 2017. Depois, uma linha do tempo com cada mudança e a norma ([`insumos/ministerios_linha_do_tempo.csv`](insumos/ministerios_linha_do_tempo.csv)): 28-29 em Temer, 22 a 23 em Bolsonaro, 37 e depois 38 em Lula 3.
- **Gasto.** De janeiro de 2014 em diante, a despesa liquidada por órgão superior do Portal da Transparência, menos o Ministério da Fazenda (que guarda a dívida pública e as transferências constitucionais a estados e municípios, que não são "orçamento de ministério" distribuível). O Portal reclassifica o passado pela estrutura atual de órgãos, então não tem o buraco da Previdência.
  - *Deflação:* os valores do Portal são nominais; dividimos pelo IPCA acumulado até o mês e multiplicamos pelo nível médio de 2014, para ficar em reais de 2014 como a planilha.
  - *Ajuste de nível:* de jan/2014 a set/2015, a planilha dá, em média, **1,214 vez** o Portal (ela inclui algo que o Portal sem a Fazenda não inclui). Multiplicamos o Portal por 1,214. Como o índice usa o log, isso só desloca a série inteira, sem mudar o crescimento.
- **Emendas.** A planilha até dezembro de 2015; depois, o pagamento mensal das emendas individuais (RP-6) do gold do `emendas-parlamentares`, deflacionado igual. 2015 na planilha dá R$ 1,7 bi; 2016 no gold, R$ 3,3 bi (reais de 2014). As emendas de 1999-2005 da planilha (o problema 1) viram **faltantes** e entram com z = 0.

Com os dados limpos, a ACP de 1995-2013 dá cargas 0,636 (ministérios), 0,682 (gasto) e **+0,361** (emendas), explicando 65,4% da variância. A carga das emendas volta a ser positiva, mas é a menor: das três moedas, é a que menos anda junto com as outras.

**A régua fica fixa em 1995-2013.** Média, desvio-padrão, pesos, mínimo e máximo vêm só do período do artigo. Assim, um mês de 2025 é medido com a mesma régua do artigo, e pode passar de 100 (mais caro que qualquer mês de 1995-2013). Como robustez, a tabela também mostra o índice com régua de 1995-2026.

## 7. O índice sem emendas

Desde a LDO 2014 (Lei 12.919/2013, art. 52), a execução das emendas individuais é obrigatória até um teto (1,2% da receita corrente líquida; 2% desde a EC 126/2022). O governo perdeu o "se" e o "quanto": o volume pago no ano deixou de ser uma moeda que ele escolhe distribuir. Ainda controla o "quando" (o ritmo do pagamento ao longo do ano, que é o assunto do desenho principal do mestrado), mas o ICG mede volume, não ritmo.

Por isso calculamos a versão **sem emendas**: só ministérios e gasto. Com duas variáveis padronizadas, o primeiro componente é sempre a média simples das duas (pesos 0,707 = 1/√2). O que muda de uma base para outra é a variância explicada: 89,9% em 1995-2013, sinal de que ministérios e gasto subiram juntos no período.

## 8. Lendo os resultados

| Mandato | ICG completo | ICG sem emendas |
|---|---|---|
| FHC 1 | 16,2 | 14,7 |
| FHC 2 | 31,6 | 30,2 |
| Lula 1 | 50,1 | 52,2 |
| Lula 2 | 66,3 | 68,7 |
| Dilma 1 | 74,9 | 78,0 |
| Dilma 2 (até abr/2016) | 66,6 | 75,9 |
| Temer | 64,4 | 61,3 |
| Bolsonaro | 56,8 | 51,3 |
| Lula 3 (até nov/2026) | 94,6 | 84,8 |

![ICG estendido](resultados/fig2_icg_estendido.png)

Como ler:

- **Escala.** 0 e 100 são o mês mais barato e o mais caro de 1995-2013 no índice antes de suavizar; suavizado, o período do artigo vai de 11,5 (jan/1995) a 78,6 (dez/2013, o pico). Lula 3, com média de 94,6, fica 16 pontos **acima** do pico do período do artigo, e passa de 100 de maio de 2025 a março de 2026.
- **Lula 3 é o mais caro** nas duas versões e em todas as variantes de robustez. Voltou a 37-38 ministérios (o nível de Dilma) com gasto real maior que o de Dilma.
- **Bolsonaro** fica abaixo de todos os mandatos desde Lula 2, puxado pelos 22-23 ministérios: o componente de ministérios dele fica 1,5 desvio-padrão abaixo da média de 1995-2013 ([fig. 3](resultados/fig3_componentes.png)).
- **A diferença entre as versões** é o peso das emendas. Lula 3 perde 10 pontos sem elas, porque a cota dobrou em 2023. Dilma 2 ganha 9, porque em 2015 se pagou pouca emenda. Temer e Bolsonaro ganham alguns pontos com as emendas, mas esse dinheiro, desde 2014, não é escolha do governo.
- **Dilma 1 antes e depois da regra:** 73,8 em 2011-2013 e 78,1 em 2014 (completo); 76,7 e 82,2 (sem emendas). O ICG sobe nas duas versões no primeiro ano da regra, mas um ano só, sem grupo de comparação, não separa a regra da eleição de 2014 (ver o METODOS.md da pasta 02).
- **Robustez.** Com os pesos da RAP, Lula 3 dá 97,4; com o gasto sem a Previdência, 87,8; com régua 1995-2026, 70,8 (completo) e 84,9 (sem emendas). A ordem no topo (Lula 3 > Dilma 1) não muda.

## 9. O que o ICG não diz

- **Não é causal.** O ICG descreve. Ele sobe quando há mais ministérios ou mais gasto, sem dizer se isso comprou votos.
- **O gasto tem tendência própria.** Aposentadorias e saúde crescem todo ano, com ou sem coalizão; 2020 tem o auxílio emergencial. Em 2022 os próprios autores passaram a corrigir o ICG pelo PIB. A variante "gasto sem Previdência" mostra que isso pesa (Lula 3 cai de 94,6 para 87,8), mas não muda a ordem.
- **A contagem de ministérios muda de critério.** Depois de 2017 usamos a contagem usual; a dos autores dava uma ou duas pastas a mais em Temer.
- **Pesos estimados mudam com a amostra.** Com régua de 1995-2026 as cargas ficam 0,34 (ministérios), 0,70 (gasto) e 0,63 (emendas): o peso dos ministérios cai porque eles despencam com Bolsonaro e voltam com Lula 3, sem acompanhar as outras moedas. Um índice por ACP é sempre relativo ao período em que foi estimado.
- **Falta a divisão entre o partido do presidente e os aliados**, a outra metade do artigo (o presidente "paga" ao próprio partido ou à coalizão?). Ela precisa do partido de cada ministro mês a mês, que o `chamberofdeputiesBrazil` tem para os gabinetes recentes. É o próximo passo natural.

## 10. Exercícios

1. **Padronização à mão.** Em novembro de 2026 havia 38 ministérios. Com a média 31,26 e o dp 5,96 de 1995-2013, qual é o z? Interprete em uma frase.
2. **Pesos iguais.** Mude o passo 4 para usar pesos 1/3, 1/3, 1/3 nos três componentes. Lula 3 continua o mais caro? Que mandato mais muda, e por quê?
3. **Sinal da carga.** No passo 2, marque as emendas de 1999-2005 como faltantes antes de calcular (`c.loc[c.data.dt.year.between(1999, 2005), 'emendas'] = None`). A carga das emendas fica positiva? Compare com a seção 6.
4. **Escala.** Explique por que as médias da série de 2022 dos autores (36,8 para FHC 1) são tão maiores que as da RAP (14,1), se o índice é "o mesmo".
5. **Deflação.** Usando `insumos/ipca_mensal_bcb433.csv`, quanto valia, em reais de 2014, R$ 1 bi pago em novembro de 2026?
6. **Para o mestrado.** O ICG sem emendas de Lula 3 (84,8) é maior que o de Dilma 1 (78,0). Isso basta para dizer que a impositividade fez o governo "pagar mais" em outras moedas (hipótese C)? Que comparação faltaria?

## 11. Glossário

| Termo | Em inglês | O que é |
|---|---|---|
| Índice composto | composite index | um número que resume várias variáveis |
| Padronizar (escore z) | standardize (z-score) | subtrair a média e dividir pelo desvio-padrão |
| Componentes principais (ACP) | principal component analysis (PCA) | método que acha as combinações das variáveis que mais variam |
| Carga | loading | o peso de uma variável num componente principal |
| Autovalor, autovetor | eigenvalue, eigenvector | a variância de um componente e a direção dele |
| Variância explicada | explained variance | fração do vaivém total que o componente captura |
| Média móvel centrada | centered moving average | média dos meses vizinhos, para tirar sazonalidade |
| Despesa liquidada | — | etapa da despesa em que o governo reconhece a dívida pelo serviço entregue |
| Deflacionar | deflate | corrigir valores pela inflação para comparar épocas |
| Emendar séries | splice | juntar duas fontes de uma mesma variável, ajustando o nível |
| Execução obrigatória (impositiva) | mandatory execution | regra que obriga o governo a pagar as emendas individuais até um teto |

**Respostas curtas.** 1: z = (38 − 31,26)/5,96 ≈ 1,13, ou seja, 1,1 desvio-padrão acima da média de 1995-2013. 4: porque o 0 e o 100 são os meses mais barato e mais caro do período usado; com 1995-2016 e outros ajustes, os extremos mudam. 5: o fator está na função `deflator_ipca` do `comum.py`; R$ 1 bi de nov/2026 vale uns R$ 0,51 bi de 2014 (os preços praticamente dobraram).
