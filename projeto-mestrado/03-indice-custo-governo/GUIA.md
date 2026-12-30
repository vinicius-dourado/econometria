# Como se constrói um índice: o Custo de Governo de Bertholini e Pereira, passo a passo

Este guia refaz, do zero, o **Índice de Custo de Governo (ICG)** de Bertholini e Pereira (2017), publicado na *Revista de Administração Pública*. É um exercício diferente dos anteriores do laboratório: não há regressão. O assunto é **como juntar várias variáveis num número só**, e o que pode dar errado no caminho. Primeiro refazemos o índice do artigo (1995-2013) com os dados dos autores; depois, por causa de erros nessa base, reconstruímos o índice de 2007 (Lula 2) a 2026 em quatro versões. Isso importa para o mestrado porque o ICG é a medida mais citada de "quanto o presidente paga para governar", e a pergunta da pesquisa (a impositividade das emendas mudou a gestão da coalizão?) passa por ele.

Cada número que aparece aqui vem dos scripts da pasta (`codigo/`); a saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Sumário

1. [A ideia do índice](#1-a-ideia-do-índice)
2. [Os dados: de onde vem cada componente](#2-os-dados-de-onde-vem-cada-componente)
3. [Passo a passo do cálculo](#3-passo-a-passo-do-cálculo)
4. [A réplica: batemos com o artigo?](#4-a-réplica-batemos-com-o-artigo)
5. [Problemas nos dados dos autores e como tratá-los](#5-problemas-nos-dados-dos-autores-e-como-tratá-los)
6. [A reconstrução de 2007 a 2026](#6-a-reconstrução-de-2007-a-2026)
7. [As quatro versões](#7-as-quatro-versões)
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

## 5. Problemas nos dados dos autores e como tratá-los

O passo 1 (`01_dados_autores.py`) olha a planilha antes de calcular qualquer coisa. Sempre faça isso: some por ano e veja se os números fazem sentido.

1. **Emendas com unidade errada em 1999-2005.** Soma anual das emendas, em R$ bi de 2014: 1,8 (1997), 2,0 (1998), **1.025 (1999), 1.533 (2000), 1.651 (2001)**, 19 a 50 (2002-2005), e de volta a 1-2,5 (2006-2013). R$ 1,5 trilhão em emendas num ano é mais que o orçamento federal inteiro.
   - *1999-2001 tem conserto.* A planilha guarda, numa aba de origem (`emendas_mens`), os valores que entraram na coluna principal. De fevereiro de 1999 a dezembro de 2001, a coluna principal é **exatamente 1.000 vezes** a aba de origem: alguém trocou "mil reais" por "reais". Dividindo por 1.000, as somas viram 1,1, 1,5 e 1,7 bi, no nível dos anos vizinhos.
   - *2002-2005 não tem.* Ali a razão entre as duas abas é 1 (as duas estão infladas do mesmo jeito) e os totais (19 a 50 bi) não correspondem a nenhum fator redondo. Parece outro conceito (talvez todo o valor autorizado, não o pago). Sem a fonte original, não dá para consertar.
   - *Decisão:* a seção 5.1 substitui esses anos por uma fonte externa para a réplica; a reconstrução começa em **janeiro de 2007**, o primeiro mandato inteiro depois do buraco. A réplica de 1995-2013 (seção 4) fica como registro de que o cálculo foi entendido.
2. **Emendas não existem em 1995-1996.** A série começa em janeiro de 1997. Só afeta a réplica.
3. **A Previdência some do gasto entre outubro de 2015 e 2016.** O gasto mensal médio cai de R$ 90 bi (jan-set/2015) para R$ 47 bi (out/2015 a dez/2016). A Previdência foi fundida ao Trabalho e depois foi para a Fazenda; a planilha não acompanhou. *Tratamento:* de 2014 em diante o gasto vem do Portal da Transparência, que reclassifica o passado pela estrutura atual de órgãos; e a versão "ajustada" (seção 6) tira a Previdência do gasto em todo o período, de forma que mudanças de pasta da Previdência deixam de importar.
4. **Inflação e crescimento da economia.** R$ 1 bi de 2026 compra uns 51% do que comprava em 2014; e a economia de 2025 é muito maior que a de 2007. *Tratamento:* todos os valores são levados a reais de 2014 pelo IPCA; e a versão ajustada mede o gasto como **porcentagem do PIB** do mês, que tira a inflação e o crescimento ao mesmo tempo.
5. **Bolsonaro sem coalizão.** Em 2019-2020 Bolsonaro não entregou ministérios a partidos: segundo os gabinetes do Ipea, 16 a 18 ministros eram sem partido e a proporcionalidade ministerial foi 0. Contar "22 ministérios" trata esse governo como se tivesse repartido 22 pastas. *Tratamento:* a versão de coalizão conta só os **ministérios de aliados**, isto é, pastas com ministro filiado a um partido que não é o do presidente.

### 5.1 Consertando as emendas com uma fonte de fora (passo 5)

Quando um dado parece errado, o melhor teste é comparar com **outra fonte que mediu a mesma coisa**. Para as emendas, a fonte é a monografia de André Luís de Jesus (Câmara dos Deputados, 2007), que tabula, ano a ano, as emendas individuais executadas de 1999 a 2006 a partir da base do Prodasem, em reais da época ([`insumos/emendas_executadas_jesus2007.csv`](insumos/emendas_executadas_jesus2007.csv)). O passo 5 (`05_replica_corrigida.py`) leva esses totais a reais de 2014 pelo IPCA e compara com a planilha:

| Ano | Planilha (R$ bi de 2014) | Jesus (R$ bi de 2014) | Razão |
|---|---|---|---|
| 1999 | 1,10 | 1,17 | 0,94 |
| 2000 | 1,53 | 1,04 | 1,48 |
| 2001 | 1,65 | 1,29 | 1,28 |
| 2002 | 19,41 | 1,04 | 18,7 |
| 2003 | 25,16 | 0,29 | 87,1 |
| 2004 | 44,06 | 1,02 | 43,1 |
| 2005 | 49,97 | 1,15 | 43,4 |
| 2006 | 1,08 | 0,79 | 1,36 |

Como ler: em 1999-2001 (já divididos por 1.000) e em 2006, as duas fontes ficam na mesma ordem de grandeza. A planilha dá, em média, 1,25 vez a monografia, o que é razoável: a monografia só conta emendas com beneficiário identificado. Isso **confirma a divisão por 1.000**. Em 2002-2005 a planilha dá de 18 a 87 vezes a fonte externa, sem um fator comum. Não há conserto; só substituição.

**Uma segunda fonte, da própria Câmara.** A Consultoria de Orçamento da Câmara publica, para cada ano de 2002 a 2017, um banco Access com a execução do orçamento e a lista de emendas aprovadas. O passo 0 (`00_emendas_camara.py`) cruza as duas coisas e calcula, por ano, quanto das emendas individuais foi aprovado na lei, empenhado e pago ([`insumos/emendas_individuais_camara_anual.csv`](insumos/emendas_individuais_camara_anual.csv)). Dois resultados:

- Em 2002-2005, o total de **todas** as emendas individuais aprovadas na lei ficou entre R$ 2,2 e 3,3 bi (reais de 2014). A planilha dá de 19 a 50 bi, de 8 a 18 vezes esse teto. Não dá para executar mais emenda do que foi aprovada: os números da planilha nesses anos estão errados, ponto.
- Em 2006, o pago total (do ano mais restos a pagar) pelas bases da Câmara é R$ 0,86 bi; por Jesus, R$ 0,79 bi. As duas fontes medem o mesmo conceito.

As bases não servem para substituir 2002-2004: só têm o fechamento do ano (nada mês a mês), a de 2003 é uma foto de abril, e sem as bases de 1999-2001 não dá para saber quais restos a pagar vieram de emendas.

Três decisões, cada uma com o motivo:

1. **2002-2005: substituídos.** Total anual de Jesus, deflacionado, vezes 1,25 (para ficar no nível da planilha), distribuído nos meses pelo **perfil médio** dos anos bons (janeiro tem 6,4% do ano; dezembro, 18,1%). Fica 1,30 / 0,36 / 1,28 / 1,44 bi. O 0,36 de 2003 é real: no primeiro ano, o governo Lula contingenciou as emendas.
2. **Jan/2001: faltante.** Depois da divisão por 1.000, esse mês tem R$ 3,9 mil, contra pelo menos R$ 20 milhões em todos os outros meses de 1997-2013. No log, um único mês assim vira o mínimo da escala 0-100 e empurra todo o resto para cima.
3. **Hipótese descartada.** Em 1999-2002 a coluna quase não cai de um mês para o outro, como se fosse acumulada no ano. Se fosse, o total do ano seria o valor de dezembro: R$ 0,12 bi em 1999, dez vezes menos que a fonte externa. A coluna é de fluxo mensal.

Resultado (pesos da RAP; 1995-1996 e jan/2001 sem emendas, com os pesos reescalados):

| Mandato | Publicado na RAP | Planilha sem consertos | Só a divisão por 1.000 | Corrigida |
|---|---|---|---|---|
| FHC 1 | 14,1 | 20,7 | 19,0 | 19,1 |
| FHC 2 | 37,2 | 55,6 | 39,7 | 38,4 |
| Lula 1 | 63,3 | 65,1 | 67,8 | 50,6 |
| Lula 2 | 69,1 | 72,1 | 68,1 | 68,5 |
| Dilma 1 | 76,0 | 79,3 | 74,8 | 74,9 |

- **A carga das emendas volta a ser positiva** (0,37 na versão corrigida, contra −0,46 na planilha sem consertos e 0,497 na RAP). O sinal negativo era efeito do erro de unidade.
- **Na versão corrigida**, FHC 2, Lula 2 e Dilma 1 ficam a 1,5 ponto do artigo. Lula 1 fica 13 abaixo, por causa de 2003.
- **A versão mais perto das médias publicadas** (distância média de 3,3 pontos) é a que só divide 1999-2001 por 1.000 e mantém 2002-2005 inflados. É um indício de que o artigo usou esses anos com o erro, o que explicaria o Lula 1 alto. A série mês a mês que os autores publicaram em 2022 confirma: a correlação dela com essa versão é 0,97, contra 0,89 com a corrigida. Mas essa versão dá carga quase zero às emendas (0,03), longe do 0,497 publicado: nenhuma versão reproduz ao mesmo tempo as médias e as cargas.
- **1995-1996 continua sem fonte.** A monografia começa em 1999.

## 6. A reconstrução de 2007 a 2026

O passo 3 (`03_componentes_publicos.py`) emenda a série dos autores com dados públicos. A regra é **usar a nova fonte só onde a antiga acaba ou quebra, e ajustar o nível nos meses em que as duas existem**.

- **Ministérios.** A planilha vai até setembro de 2017. Depois, uma linha do tempo com cada mudança e a norma ([`insumos/ministerios_linha_do_tempo.csv`](insumos/ministerios_linha_do_tempo.csv)): 28-29 em Temer, 22 a 23 em Bolsonaro, 37 e depois 38 em Lula 3.
- **Ministérios de aliados.** Dos gabinetes do Ipea: em cada mês, o gabinete em vigor no dia 15; da lista "partido(ministérios, cadeiras)" tiramos o partido do presidente e os sem partido. Média anual: 13 em 2007, 11 a 12 em Dilma 1, 7,5 em 2018, **0 em 2019-2020**, 2 em 2021, 3,5 em 2022, 16 em Lula 3. O Ipea vai até abril de 2024; depois mantemos o último gabinete.
- **Gasto.** De janeiro de 2014 em diante, a despesa liquidada por órgão superior do Portal da Transparência, menos o Ministério da Fazenda (que guarda a dívida pública e as transferências constitucionais a estados e municípios, que não são "orçamento de ministério" distribuível). O Portal dá valores nominais: dividimos pelo IPCA e multiplicamos pelo nível de 2014. De jan/2014 a set/2015 a planilha dá, em média, **1,214 vez** o Portal; multiplicamos o Portal por isso. Como o índice usa o log, isso só desloca a série inteira, sem mudar o crescimento.
- **Gasto sem Previdência, % do PIB.** O mesmo, sem a Previdência (razão de ajuste 1,303), dividido pelo PIB nominal do mês (série 4380 do Banco Central). Fica entre 10% e 12,5% do PIB em quase todos os anos; **2020 dá 18,1%**, o gasto da pandemia.
- **Emendas.** A planilha até dezembro de 2015; depois, o pagamento mensal das emendas individuais (RP-6) do gold do `emendas-parlamentares`, deflacionado igual. Em R$ bi de 2014: 1,7 em 2015 (planilha), 3,3 em 2016, 6,3 em 2018, 12,6 em 2023 (a cota dobrou com a EC 126/2022).
- **Emendas discricionárias.** As que o governo ainda escolhe se paga e quanto. Antes de 2014, todas as individuais. Depois: 2017-2019 as de bancada (RP-7); de 2020 em diante as de comissão e de relator (RP-8 + RP-9). O gold só dá o total pago por ano dessas, então cada mês recebe 1/12 do ano. 2014-2016 fica **faltante**: o gold não separa as RPs antes de 2017. Em R$ bi de 2014: 2,4 (2017), 2,9 (2019), **12,7 (2020)**, 9,3 (2021), 2,4 (2023), 5,6 (2024).

**Os pesos.** O passo 4 (`04_serie_estendida.py`) primeiro estima a ACP só com 2007-2026, como diagnóstico. O resultado é instrutivo: na versão original as cargas saem **−0,41** (ministérios), +0,70 (gasto) e +0,59 (emendas), explicando só 48% da variância. A carga dos ministérios fica **negativa** porque, em 2007-2026, o número de pastas caiu (Temer, Bolsonaro) justo quando gasto e emendas subiam. Um índice com essa carga diria que "mais ministérios = governo mais barato", o contrário do conceito. Na versão de duas variáveis a correlação é quase nula (−0,16) e o sinal fica indefinido.

Lição: **a ACP só serve para pesar um índice se os componentes andam juntos no período**. Em 1995-2013 andavam (os três cresceram); em 2007-2026 não. Por isso a reconstrução usa os **pesos da RAP** (0,619 ministérios, 0,608 gasto, 0,497 emendas), aplicados ao componente equivalente de cada versão. Como são quase iguais, o índice é, na prática, a média dos componentes padronizados.

**A régua.** Média, desvio-padrão, mínimo e máximo vêm de 2007-2026: 0 = mês mais barato e 100 = mês mais caro do período, antes da média móvel. Suavizado, o índice ajustado vai de 27,1 (jul/2021) a 71,9 (jan/2026).

**Reponderação.** Quando um componente falta num mês (as emendas discricionárias de 2014-2016), o índice usa os que existem e reescala os pesos para somarem o mesmo total. Exemplo: se faltam as emendas, o bruto é (0,619 × z_min + 0,608 × z_gasto) × (0,619 + 0,608 + 0,497) / (0,619 + 0,608). Pôr z = 0 (como na réplica) puxaria esses meses para a média; reponderar evita isso.

## 7. As quatro versões

| Versão | Ministérios | Gasto | Emendas |
|---|---|---|---|
| original | todos | log do gasto real | log das emendas individuais pagas |
| ajustado | todos | log do gasto sem Previdência, % do PIB | log das emendas individuais pagas |
| ajustado sem emendas | todos | log do gasto sem Previdência, % do PIB | — |
| coalizão | só de aliados | log do gasto sem Previdência, % do PIB | log das emendas discricionárias |

Por que **sem emendas**: desde a LDO 2014 (Lei 12.919/2013, art. 52), a execução das emendas individuais é obrigatória até um teto (1,2% da receita corrente líquida; 2% desde a EC 126/2022). O governo perdeu o "se" e o "quanto": o volume pago no ano deixou de ser uma moeda que ele escolhe distribuir. Ainda controla o "quando" (o ritmo do pagamento, assunto do desenho principal do mestrado), mas o ICG mede volume, não ritmo.

Por que **coalizão**: é a versão mais próxima da ideia do artigo, o que o presidente **escolhe** dar aos aliados. Troca o número total de pastas pelas pastas entregues a outros partidos e as emendas obrigatórias pelas que continuam discricionárias.

## 8. Lendo os resultados

| Mandato | Original | Ajustado | Ajustado sem emendas | Coalizão |
|---|---|---|---|---|
| Lula 2 | 39,8 | 52,9 | 45,2 | 35,2 |
| Dilma 1 | 51,6 | 55,7 | 48,6 | 31,5 |
| Dilma 2 (até abr/2016) | 47,4 | 52,5 | 48,8 | 49,7 |
| Temer | 41,7 | 45,4 | 33,6 | 36,2 |
| Bolsonaro | 36,0 | 38,2 | 24,2 | 33,9 |
| Lula 3 (até nov/2026) | 70,1 | 64,3 | 50,7 | 57,5 |

![ICG reconstruído](resultados/fig2_icg_estendido.png)

Como ler:

- **Escala.** Um 64,3 quer dizer "64% do caminho entre o mês mais barato e o mais caro de 2007-2026". Os números não são comparáveis com os da RAP (outra régua, outro período).
- **Lula 3 é o mais caro em todas as versões.** Voltou a 37-38 ministérios, com 16 para aliados (o maior número desde 2007), e paga a maior cota de emendas da série.
- **Original × ajustado.** Passar o gasto para % do PIB e sem Previdência tira de Lula 3 uns 6 pontos e põe 13 em Lula 2: parte do "custo" crescente da versão original é só a economia e a Previdência crescendo.
- **Sem emendas, a distância encolhe.** Lula 3 fica 50,7, só 2 pontos acima de Dilma 1 (48,6) e Dilma 2 (48,8). O que separa Lula 3 dos governos Dilma é, sobretudo, a cota de emendas obrigatórias, que não é escolha do governo.
- **Bolsonaro** é o mais barato nas versões original, ajustada e sem emendas, puxado pelos 22-23 ministérios ([fig. 3](resultados/fig3_componentes.png)).
- **Na versão de coalizão, Bolsonaro passa Dilma 1** (33,9 contra 31,5). Sem ministérios para aliados em 2019-2020, ele pagou em emendas de relator (RP-9): a versão de coalizão sobe de 19 em 2019 para 48 em 2020. Em 2007-2026, ministérios de aliados e emendas discricionárias têm correlação de **−0,53**: quando uma moeda cai, a outra sobe. É um indício descritivo a favor da hipótese C do mestrado (outras moedas ganharam peso), não uma prova.
- **Dilma 2 na versão de coalizão (49,7)** está alta em parte porque 2014-2016 não tem emendas discricionárias: ali o índice é só ministérios de aliados e gasto.
- **Dilma 1 antes e depois da regra:** de 2011-2013 para 2014, o ajustado vai de 54,1 a 60,6, o sem emendas de 46,5 a 55,0 e o de coalizão de 27,6 a 43,2. Sobe em todas, mas um ano só, sem grupo de comparação, não separa a regra da eleição de 2014 (ver o METODOS.md da pasta 02).

## 9. O que o ICG não diz

- **Não é causal.** O ICG descreve. Ele sobe quando há mais ministérios, gasto ou emendas, sem dizer se isso comprou votos.
- **Pesos emprestados.** Os pesos são os da RAP, estimados em 1995-2013. Pesos iguais dariam quase o mesmo; pesos estimados em 2007-2026 não fazem sentido (seção 6).
- **2020 é a pandemia.** O gasto sem Previdência chega a 18% do PIB; o pico de 2020 nas versões ajustadas é em parte isso, não coalizão.
- **Composição partidária depois de abril de 2024** é a do último gabinete do Ipea; mudanças de ministros de Lula 3 depois disso não entram.
- **Emendas discricionárias anuais.** O gold não data os pagamentos de RP-8 e RP-9, então o índice de coalizão não vê o ritmo dentro do ano.
- **Contagem de ministérios.** Depois de 2017 usamos a contagem usual, que pode diferir da dos autores em uma ou duas pastas.

## 10. Exercícios

1. **Padronização à mão.** Em novembro de 2026 havia 38 ministérios. Com a média 33,49 e o desvio-padrão 6,21 de 2007-2026, qual é o z? Interprete em uma frase.
2. **Pesos iguais.** No passo 4, troque os pesos da RAP por 1, 1, 1. A ordem dos mandatos muda em alguma versão?
3. **Sinal da carga.** Rode a ACP de 2007-2026 só com ministérios de aliados e emendas discricionárias. Que sinal sai, e o que isso diz sobre as duas moedas?
4. **Reponderação.** Troque a reponderação por z = 0 nos meses faltantes. Quanto muda Dilma 2 na versão de coalizão? Por quê?
5. **% do PIB.** Por que dividir pelo PIB tira, de uma vez, a inflação e o crescimento da economia?
6. **Para o mestrado.** A versão sem emendas de Lula 3 (50,7) é quase igual à de Dilma 1 (48,6). Isso basta para dizer que a impositividade não mudou o custo de governar? Que comparação faltaria?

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
| Reponderar | reweight | reescalar os pesos dos componentes disponíveis quando um falta |
| % do PIB | share of GDP | valor dividido pelo tamanho da economia no mesmo período |
| Proporcionalidade ministerial | cabinet coalescence | quanto a divisão das pastas entre partidos segue o tamanho das bancadas |

**Respostas curtas.** 1: z = (38 − 33,49)/6,21 ≈ 0,73, ou seja, 0,7 desvio-padrão acima da média de 2007-2026. 3: sinais opostos (a correlação é −0,53): o governo trocou uma moeda pela outra. 4: Dilma 2 cai, porque z = 0 põe as emendas de 2015-2016 na média, enquanto a reponderação deixa o índice só com ministérios e gasto. 5: PIB e gasto são medidos em reais do mesmo mês, então a inflação se cancela na divisão; e o PIB cresce com a economia.
