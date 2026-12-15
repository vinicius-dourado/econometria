# Primeiros experimentos do projeto de mestrado: emendas e gestão de coalizão (caps. 2 e 3)

Este guia aplica o que os capítulos 2 e 3 do Wooldridge ensinam (regressão simples, regressão múltipla, viés de variável omitida e parcialização) à pergunta do mestrado: **a impositividade e a cota fixa das emendas afetaram a gestão de coalizão do governo?**

Os experimentos são **exploratórios**. Eles servem para treinar o método nos nossos dados e para ver onde a pergunta é difícil, não para concluir. Dois limites valem para tudo o que segue:

1. **Sem inferência.** Os capítulos 2 e 3 não ensinam erros-padrão, testes nem intervalos de confiança (isso é o cap. 4). Uma diferença de 1 ponto percentual pode ser puro ruído. Nenhum número aqui é "significativo" ou "não significativo".
2. **Correlação, não efeito.** Nenhum desenho abaixo isola um efeito causal. O guia diz, em cada caso, por que não.

**Fontes.** As votações, os gabinetes e os cargos vêm do `chamberofdeputiesBrazil`. As emendas vêm do **gold do `emendas-parlamentares`** (bucket `gs://dados-emendas-parlamentares/data/gold`, versão de 14/12/2026):

- `emendas/dim_emenda`: autorizado, empenhado e pago de cada emenda pelo SIGA Brasil, por exercício;
- `emendas/fato_parte`: cada pedaço de cada emenda (uma nota de empenho, um plano de ação do Pix), **com a data do pagamento**;
- `emendas/ponte_autor_ano`: a ligação autor da emenda → deputado;
- `emendas/ponte_emenda_apoiador`: quem apoiou as emendas de relator e de comissão;
- `emendas/ponte_emenda_solicitante_saude`: quanto cada parlamentar pediu das emendas de comissão da saúde (2025-2026).

> **Versões deste guia.** A 1ª (PR #7) usou o bronze de empenhos do `chamberofdeputiesBrazil`, que cobria menos da metade do empenhado e não tinha o RP-9. A 2ª (PR #8) passou para o gold, mas só com valores **anuais**. Esta 3ª usa o gold de 14/12/2026, em que o `fato_parte` ganhou a data de pagamento de quase toda parte paga: das notas de empenho pela ordem bancária do Portal da Transparência (desde 11/12) e do Pix pago segundo o SIGA quando o TransfereGov parou de publicar, em junho de 2026 (desde 14/12). Os valores anuais do SIGA e a lista de apoiadores não mudaram, por isso os Experimentos 1, 2 e 4 dão os mesmos números. **Novidades:** os Experimentos 5 e 6, sobre **quando** o dinheiro chega, e a Lição 3.4, com os pedidos de emendas de comissão em reais. **Correção:** nas regressões por governo, 2016 entrava duas vezes (cada deputado tem uma linha com Dilma e outra com Temer); agora a coluna Temer usa só as linhas do governo Temer. Isso muda a coluna Temer das Lições 2.5 e 3.2.

As hipóteses que o projeto quer testar:

| | Hipótese | Experimento |
|---|---|---|
| A | O governo ficou mais fraco: menos apoio nas votações de seu interesse | 1, 2, 5 e 6 |
| B | Mudou **com quem** o governo negocia | 2, 3 e 5 |
| C | As **outras moedas** (pastas, RP-8, RP-9) ganharam peso | 2, 4 e 6 |
| D | O governo passou a depender mais de **líderes e caciques** | 3, 5 e 6 |

## Como rodar

```bash
# 1. o chamberofdeputiesBrazil precisa estar clonado ao lado do econometria (ou aponte CHAMBER_DIR)
# 2. acesso ao gold: variável GCS_SA_KEY_JSON com o JSON da conta de serviço só de leitura
#    (ou GOLD_DIR apontando para uma cópia local das tabelas)
pip install -r requirements.txt
cd projeto-mestrado/01-experimentos-caps-02-03
python codigo/rodar_tudo.py      # baixa as tabelas do gold, monta o painel e roda os seis experimentos
GOLD_ATUALIZAR=1 python codigo/rodar_tudo.py   # o mesmo, baixando de novo o gold (quando o pipeline o atualizar)
```

As tabelas do gold ficam em `dados/gold/` (fora do Git). Sem `GOLD_ATUALIZAR=1`, os scripts reusam a cópia que já está lá. A saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt). Cada resultado vem seguido de linhas `->` com a leitura do número.

## Sumário

1. [Os dados: o painel deputado × ano](#1-os-dados-o-painel-deputado--ano)
2. [Experimento 1: o apoio caiu depois da EC 86?](#2-experimento-1-o-apoio-caiu-depois-da-ec-86)
3. [Experimento 2: mais emendas pagas, mais apoio?](#3-experimento-2-mais-emendas-pagas-mais-apoio)
4. [Experimento 3: para quem vai o dinheiro?](#4-experimento-3-para-quem-vai-o-dinheiro)
5. [Experimento 4: as outras moedas](#5-experimento-4-as-outras-moedas)
6. [Experimento 5: quem recebe primeiro?](#6-experimento-5-quem-recebe-primeiro)
7. [Experimento 6: o dinheiro chega antes das votações apertadas?](#7-experimento-6-o-dinheiro-chega-antes-das-votações-apertadas)
8. [O que os dados ainda não deixam fazer](#8-o-que-os-dados-ainda-não-deixam-fazer)
9. [O que aprendemos e os próximos passos](#9-o-que-aprendemos-e-os-próximos-passos)
10. [Exercícios](#10-exercícios)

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
| `autorizado_mi`, `emendas_mi`, `pago_mi` | Autorizado (dotação), empenhado e pago das emendas individuais (RP-6) do deputado no exercício | R$ milhões correntes | gold `emendas/dim_emenda` (SIGA), 2015 em diante |
| `exec_emp`, `exec_pag` | Empenhado ÷ autorizado e pago ÷ autorizado: a fração da cota que o governo empenhou e pagou no ano | 0 a 1 | idem |
| `apoios_rp9`, `apoios_rp8` | Quantas emendas de relator (2020-2022) ou de comissão (2023-2026) o deputado apoiou | contagem | gold `emendas/ponte_emenda_apoiador` |
| `rp8_saude_mi` | Quanto o deputado **pediu** das emendas de comissão da saúde (adições menos reduções) | R$ milhões, 2025 e 2026 | gold `emendas/ponte_emenda_solicitante_saude` (Fundo Nacional de Saúde) |
| `frac_ate_jun`, `frac_no_ano` | Parte da cota autorizada paga até 30 de junho e até 31 de dezembro do próprio exercício | 0 a 1 | gold `emendas/fato_parte` (datas) |
| `dia_metade` | Dias entre 1º de janeiro do exercício e o dia em que o deputado completou metade do que recebeu em 24 meses | dias | idem |
| `frac_ff`, `frac_pix` | Parte do pago que foi pela saúde fundo a fundo e por transferência especial (Pix) | 0 a 1 | idem |

Duas observações sobre as emendas:

- **A ligação autor → deputado é a do gold** (`ponte_autor_ano`): código de autor de 4 dígitos × exercício → `deputado_id`. **81,0%** do empenhado RP-6 fica ligado a um deputado federal; os outros 19% são de senadores, que não estão na Câmara.
- **A emenda paga no ano t foi apresentada em t-1**, por quem era deputado então. No primeiro ano de cada legislatura (2015, 2019, 2023), os estreantes não têm emenda. Por isso esses anos saem de algumas regressões.

Os apoiadores de RP-8 e RP-9 vêm sem valor: a fonte registra quem pediu, mas uma emenda tem vários pedidos e somar o dinheiro por apoiador contaria o mesmo real várias vezes. Usamos a contagem, ou se o deputado apoiou alguma (0 ou 1).

Só entram deputados com pelo menos 20 votações no ano (`MIN_VOTOS_ANO`), para a fração de apoio não ser calculada com 2 ou 3 votos.

### A segunda base: pagamentos por deputado e por dia

O mesmo script grava `dados/pagamentos_rp6_dia.parquet`: quanto das emendas individuais de cada deputado foi pago em cada dia, separado pelo caminho do dinheiro (saúde fundo a fundo, Pix, outros). É o painel "P2" que o desenho 6-c.1 do `chamberofdeputiesBrazil` pede. São 146.355 linhas, 1.284 deputados, de 2016 a 10/12/2026. De onde vem a data, em fração do valor pago (R$ 143,1 bi de RP-6, inclusive senadores):

| Fonte da data | Fração do pago | O que é |
|---|---|---|
| Depósito do Fundo Nacional de Saúde | 36,4% | Saúde fundo a fundo: a data em que o dinheiro caiu no fundo municipal ou estadual |
| Ordem bancária do Portal da Transparência | 25,4% | Notas de empenho fora do Pix: a 1ª ordem bancária da nota (novidade do gold de 11/12) |
| TransfereGov | 24,0% | Pix: a ordem bancária registrada no plano de ação |
| Siconv | 13,7% | Convênios: o 1º desembolso |
| Sem data | 0,4% | Fica de fora |

Uma parte paga em várias vezes entra inteira na data do **primeiro** pagamento. Isso acontece com 7% do valor; atrasa um pouco a data "verdadeira" de quem recebe em parcelas.

---

## 2. Experimento 1: o apoio caiu depois da EC 86?

Script: `codigo/01_apoio_antes_depois.py`. Hipótese A.

> **Correção (15/12/2026).** A execução obrigatória das emendas individuais começou em **2014**, pela LDO 2014 (Lei 12.919/2013, art. 52); a EC 86 (março de 2015) só a levou para a Constituição. Este experimento trata 2014 como "antes". Com o corte em 2014, o efeito do Experimento 1 muda de sinal e deixa de ser significativo. As lições sobre o método continuam valendo; o resultado, não. Ver [`02-inferencia-cap-04/METODOS.md`](../02-inferencia-cap-04/METODOS.md).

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

A figura mostra o apoio médio (azul) e a fração na base (cinza). Note o período Bolsonaro: a base partidária, medida por ministérios, quase zera, e o apoio continua perto de 76%. Algo além das pastas sustentou o voto nesses anos. É exatamente onde entra o RP-9 (hipótese C), que o Experimento 4 mede.

---

## 3. Experimento 2: mais emendas pagas, mais apoio?

Script: `codigo/02_emendas_e_apoio.py`. Hipóteses A, B e C. Amostra: 5.569 deputado × ano com emenda autorizada, de 2015 a 2026.

**Pergunta causal.** Se o governo pagasse uma fração maior da cota de um deputado, com o resto constante, quanto subiria o apoio dele?

### Lição 2.1: antes de regredir, olhe se o x varia

```
ano   autorizado médio   DP     fração empenhada   DP      fração paga   DP
2015      16,32          0,01       0,438         0,062       0,363     0,089
2017      15,35          0,71       0,788         0,047       0,692     0,101
2019      15,42          0,01       0,955         0,068       0,868     0,110
2022      18,40          0,00       0,981         0,040       0,949     0,080
2024      37,87          0,00       0,985         0,045       0,948     0,084
2026      40,25          0,03       0,911         0,093       0,676     0,202
```
(R$ milhões; DP = desvio-padrão entre deputados)

| Número | O que quer dizer |
|---|---|
| 0,00 a 0,03 | Desde 2019, o **autorizado é o mesmo para todos** os deputados. É a cota fixa: o governo não escolhe quanto cada um tem |
| 37,87 | Cota de R$ 37,9 milhões por deputado em 2024. Ela dobra em 2023 com a EC 126/2022 |
| 0,438 → 0,955 | A fração da cota **empenhada** sai de 44% em 2015 para mais de 95% a partir de 2018 |
| 0,04 a 0,07 | Desde 2018, a fração empenhada quase não varia entre deputados |
| 0,06 a 0,20 | O que ainda varia é a fração **paga** dentro do ano |

A fórmula da inclinação no cap. 2 é b̂₁ = cov(x, y) ÷ var(x). Se x quase não varia, não há o que comparar: a fração empenhada depois de 2018 não pode explicar nada. Por isso o x deste experimento é a **fração paga** (`exec_pag`). Este quadro já é um resultado para a hipótese A: a impositividade "pegou". Em poucos anos, a decisão sobre **quanto** cada deputado recebe saiu das mãos do governo. Sobrou o **ritmo**.

### Lição 2.2: regressão simples

```
apoio_gov = b0 + b1·frac_paga + u        b0 = 0,6971   b1 = 0,0816   R² = 0,004
```

| Número | O que quer dizer |
|---|---|
| 0,0816 | Um deputado com 10 pontos percentuais a mais da cota paga no ano vota com o governo **0,8 p.p. a mais**. Entre quem recebeu 70% e quem recebeu 100%, 2,4 p.p. |
| 0,004 | A fração paga, sozinha, explica 0,4% da diferença de apoio entre deputados |

### Lição 2.3: regressão múltipla e viés de variável omitida

```
                 simples   + base e cargos    + ano
frac_paga         0,0816       0,1676         0,1961
na_base                        0,2264         0,2738
lider                          0,0515         0,0452
pres_comissao                  0,0002         0,0025
R²                0,004        0,196          0,280
```

| Número | O que quer dizer |
|---|---|
| −0,149 | Correlação entre fração paga e na_base (na saída). Deputados da base receberam, em média, uma fração um pouco **menor** |
| 0,0816 → 0,1676 | Com a base constante, o coeficiente **dobra** |
| 0,1961 | Dentro do mesmo ano (uma dummy por ano, prévia do cap. 7), 10 pontos a mais da cota paga andam junto com **2,0 p.p.** de apoio |
| 0,2738 | Estar na base vale **27,4 p.p.**, quase 14 vezes o efeito de receber 10 pontos a mais da cota |

O viés tem o sinal que a Tabela 3.2 do livro prevê: na_base aumenta o apoio (b₂ > 0) e anda **contra** a fração paga (correlação < 0), então a regressão simples tinha **viés para baixo**. Omitir a base escondia metade da associação.

### Lição 2.4: parcialização (Frisch-Waugh-Lovell)

```
b1 da múltipla com ano:                0,196051
b1 de apoio_gov ~ resíduo de frac_paga: 0,196051
```

O passo a passo: (1) regredir a fração paga em base, cargos e anos; (2) guardar o resíduo, que é a parte da fração paga que essas variáveis não explicam; (3) regredir o apoio nesse resíduo. A inclinação é idêntica à da múltipla. É a seção 3.2 do livro ("interpretação de parcialização"): a regressão múltipla só usa a variação de x que sobra depois de tirar os controles.

![Parcialização](resultados/fig2_parcializacao.png)

### Lição 2.5: a relação mudou entre governos?

```
                 Temer    Bolsonaro    Lula 3
frac_paga        0,0889    0,3663      0,2287
na_base          0,2664    0,2541      0,2788
lider            0,0582   -0,0260      0,1227
R²               0,392     0,096       0,310
```

| Número | O que quer dizer |
|---|---|
| 0,0889 | No governo Temer, 10 pontos a mais da cota paga andam junto com **0,9 p.p.** de apoio |
| 0,3663 | No Bolsonaro, **3,7 p.p.** |
| 0,2287 | No Lula 3, **2,3 p.p.** |
| 0,25 a 0,28 | O peso de estar na base é quase o mesmo nos três governos |

A associação entre ritmo de pagamento e voto é maior depois de 2019 do que no governo Temer, quando a fração paga ainda variava mais. Se isso sobreviver aos testes do cap. 4 e aos efeitos fixos dos caps. 13-14, é uma pista para a hipótese B: com o volume fixo, o governo passou a usar o **momento** do pagamento para premiar o voto individual. Sem erros-padrão, ainda não sabemos se as diferenças entre colunas são maiores que o ruído. Os Experimentos 5 e 6 olham o momento direto, com a data de cada pagamento.

### Lição 2.6: a moeda discricionária como x binário

```
                 RP-9 2020-22   RP-8 2023-26
apoiou_rp9          0,0557
apoiou_rp8                         0,1789
frac_paga           0,3164         0,1188
na_base             0,2458         0,2443
R²                  0,107          0,385
```

| Número | O que quer dizer |
|---|---|
| 27,3% e 74,5% | Fração dos deputados que aparecem como apoiadores de alguma emenda de relator (2020-22) e de comissão (2023-26) |
| 0,0557 | Quem apoiou emenda de relator votou com o governo Bolsonaro **5,6 p.p. a mais**, com fração paga, base, cargos e ano constantes |
| 0,1789 | Quem apoiou emenda de comissão votou com o governo Lula 3 **17,9 p.p. a mais** |

Com x binário, o coeficiente é a diferença média de y entre os dois grupos, com o resto constante. Dois cuidados:

- **A lista de apoiadores do RP-9 é incompleta.** Ela só foi publicada depois da ordem do STF; quem não aparece pode ter recebido sem registro. Isso é erro de medida no x (cap. 9).
- **Quem não apoia emenda de comissão é sobretudo a oposição.** No PL, só 41% dos deputados apoiaram alguma; no PSOL, 9%; nos outros partidos grandes, de 83% a 92%. Com uma dummy por partido, o coeficiente cai de 17,9 para **8,2 p.p.** Boa parte da diferença era o partido, que `na_base` não capta inteiro.

---

## 4. Experimento 3: para quem vai o dinheiro?

Script: `codigo/03_quem_recebe.py`. Hipóteses B e D. Aqui a emenda é o **y**: a pergunta é para quem o dinheiro vai, não o efeito dele sobre o voto.

### Lição 3.1: a desigualdade da fração paga

```
ano    média   DP      coef. de variação
2016   0,690   0,128   0,186
2018   0,857   0,109   0,127
2020   0,880   0,104   0,119
2022   0,949   0,080   0,084
2023   0,963   0,058   0,060
2025   0,921   0,101   0,109
2026   0,676   0,202   0,299
```

| Número | O que quer dizer |
|---|---|
| 0,186 | Coeficiente de variação (DP ÷ média) de 2016: a fração paga do deputado típico fica 19% acima ou abaixo da média |
| 0,15 → 0,10 → 0,09 | Médias de 2016-18, 2020-22 e 2023-25. A desigualdade **cai**: quase todos recebem quase tudo dentro do ano |
| 0,299 | 2026 ainda está em curso, com o pagamento acontecendo; a fração paga é menor e mais desigual |

### Lição 3.2: a mesma regressão em três governos

```
frac_paga = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + dummies de ano + u

                 Temer    Bolsonaro    Lula 3
na_base          0,0030    0,0070     -0,0013
lider            0,0010   -0,0044      0,0137
pres_comissao    0,0084    0,0073      0,0130
apoio_gov        0,0459    0,0463      0,0884
R²               0,329     0,108       0,453
```

| Número | O que quer dizer |
|---|---|
| 0,0459 | No governo Temer, votar 100% com o governo em vez de 0% anda junto com **4,6 p.p.** a mais da cota paga no ano |
| 0,0463 | No Bolsonaro, 4,6 p.p. |
| 0,0884 | No Lula 3, 8,8 p.p. Mas sem 2026 o coeficiente vira **−0,3 p.p.** e o R² cai para 0,024 |
| perto de zero | Estar na base, ser líder ou presidir comissão quase não muda a fração paga, com o voto constante |

A coluna do Lula 3 vem quase toda de 2026: até a data da extração, quem vota com o governo tinha recebido uma fração maior da cota no ano eleitoral. Isso aponta para o canal do **momento** do pagamento (desenho 6-c.1), que uma fração anual mal capta. Os Experimentos 5 e 6 medem esse canal com a data de cada pagamento.

### Lição 3.3: quem entra nas moedas discricionárias (y binário)

```
apoiou (0 ou 1) = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + dummies de ano + u

                 RP-9 (2020-22)   RP-8 (2023-26)
na_base             0,0956           0,0099
lider               0,1241           0,1255
pres_comissao       0,1130           0,0744
apoio_gov           0,1835           0,6161
R²                  0,044            0,233
```

Com y binário, a regressão de MQO se chama **modelo de probabilidade linear** (cap. 7): cada coeficiente é a mudança na probabilidade de o deputado aparecer como apoiador.

| Número | O que quer dizer |
|---|---|
| 0,1241 e 0,1255 | Ser líder aumenta em **12 p.p.** a probabilidade de apoiar emenda de relator e também de comissão |
| 0,1130 e 0,0744 | Presidir comissão: +11 p.p. no RP-9 e +7 p.p. no RP-8 |
| 0,0956 → 0,0099 | Estar na base pesava 10 p.p. no RP-9 e quase nada no RP-8 |
| 0,1835 → 0,6161 | Votar 100% com o governo em vez de 0%: +18 p.p. no RP-9 e **+62 p.p.** no RP-8 |
| 0,044 | No RP-9, a política medida aqui explica só 4% de quem apoiou; no RP-8, 23% |

Duas pistas:
- **Hipótese D:** nas duas moedas discricionárias, líderes e presidentes de comissão aparecem mais como apoiadores, e o peso é parecido nos dois governos. O canal dos caciques existe, mas não cresceu na troca de RP-9 por RP-8.
- **Hipótese B:** no RP-8, o que prevê quem entra é o **voto do deputado**, não o partido estar na base. No RP-9 era mais disperso (R² de 0,04). Lembre da Lição 2.6: a oposição quase não entra no RP-8, e isso infla o coeficiente de apoio_gov.

### Lição 3.4: a moeda de comissão em reais (saúde, 2025 e 2026)

A Lição 3.3 só sabe se o deputado aparece na lista de apoiadores. Para as emendas de comissão da **saúde**, o Fundo Nacional de Saúde publica quanto cada parlamentar **pediu** para cada beneficiário. Somando por deputado:

```
ano    deputados   média   1º quartil   mediana   3º quartil   máximo
2025      536       6,89      0,0         5,0        7,16       273,28
2026      540       7,08      0,0         5,5        7,98       132,39
(R$ milhões)

rp8_saude_mi = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + u

                 2025      2026
Intercept        2,37      1,57
na_base         -1,03     -0,00
lider           34,14     26,44
pres_comissao   -1,35     -0,52
apoio_gov        5,30      6,19
R²               0,186     0,228
```

| Número | O que quer dizer |
|---|---|
| 5,0 | O deputado mediano pediu **R$ 5 milhões** de emendas de comissão da saúde em 2025. Um quarto dos deputados não pediu nada |
| 49,5% | Os 10% que mais pediram ficam com metade de tudo o que os deputados pediram em 2025 (42,3% em 2026). A cota individual é igual para todos; esta moeda, não |
| 34,14 | Um líder pediu **R$ 34 milhões a mais** que um deputado comum com a mesma base, comissão e voto. É quase 7 vezes o pedido mediano |
| 5,30 | Votar 100% com o governo em vez de 0% anda junto com R$ 5,3 milhões a mais pedidos |
| −1,35 | Presidir comissão permanente não aumenta o pedido. Quem preside a comissão não é, necessariamente, quem distribui a emenda dela |

Cuidados: (1) é o **pedido**, não autoria nem pagamento; o gold avisa que somar por parlamentar não é atribuir a emenda a ele. Aqui a soma mede **acesso** à moeda, não dinheiro entregue. (2) Valores negativos são reduções maiores que as adições. (3) Só saúde e só 2025-2026.

**Para a hipótese D**, é a evidência mais direta do guia: na moeda de comissão, o líder pesa muitas vezes o deputado comum, e o peso não vem de presidir comissão.

---

## 5. Experimento 4: as outras moedas

Script: `codigo/04_outras_moedas.py`. Hipótese C. Agora com a série completa do SIGA, inclusive o RP-9.

```
ano   individual   bancada   comissão   relator   total   % discricionárias   proporcionalidade das pastas
2019     8,54        4,43       0,00       0,00     12,97      0,0%              12,4
2020     9,23        5,86       0,58      19,74     35,41     57,4%               0,0
2021     9,46        7,22       0,00      16,72     33,40     50,1%               8,3
2022    10,72        5,79       0,31       8,64     25,46     35,1%              17,3
2023    20,89        7,62       6,87       0,00     35,38     19,4%              74,2
2024    24,69        8,48      11,73       0,00     44,90     26,1%              71,1
2025    24,28       11,55      11,25       0,00     47,08     23,9%              75,9
```
(empenhado, R$ bilhões correntes; discricionárias = RP-8 + RP-9)

| Número | O que quer dizer |
|---|---|
| 19,74 | Em 2020, o RP-9 empenhou R$ 19,7 bi, mais do que o dobro das individuais |
| 57,4% | Fatia discricionária do empenhado em emendas em 2020, o pico da série |
| 0,0 a 17,3 | Proporcionalidade das pastas nos anos Bolsonaro: o governo quase não deu ministérios aos partidos |
| 0,31 → 6,87 → 11,73 | O RP-8 explode quando o RP-9 acaba (STF, dez./2022) |
| 10,72 → 20,89 | As individuais dobram em 2023: a EC 126/2022 levou metade do antigo RP-9 para a moeda impositiva |
| 19% a 26% | Fatia discricionária no Lula 3, menos da metade da do Bolsonaro |

Leitura para a hipótese C: os anos Bolsonaro juntam pastas perto de zero e a maior fatia discricionária da série. Sem pastas para os partidos, a coalizão foi paga com outra moeda. No Lula 3, as pastas voltam, a fatia discricionária cai e a impositiva cresce. Uma ressalva: RP-7 de 2015-2016 e RP-8 antes de 2020 aparecem zerados no gold; vale conferir se é ausência na extração do SIGA.

![Moedas](resultados/fig4_moedas.png)

### Lição 4.1: regressões com 12 e 20 observações

```
                 pastas    discricionárias    as duas
prop_v1          0,0002                       -0,0010
frac_discr                  -0,0858           -0,1894
R²               0,006       0,096             0,312
n                20          12                12
```

| Número | O que quer dizer |
|---|---|
| 0,0002 | 10 pontos a mais de proporcionalidade das pastas andam junto com 0,2 p.p. de apoio médio no ano. Praticamente nada |
| −0,0858 | 10 pontos percentuais a mais de RP-8 + RP-9 no total andam junto com 0,9 p.p. **a menos** de apoio médio |

Nenhuma das duas moedas, sozinha, acompanha o apoio médio entre anos. Isso é compatível com a ideia de **substituição**: o apoio fica parecido porque, quando uma moeda falta, outra entra no lugar. Mas com 12 ou 20 anos um ano atípico (2015, a crise de Dilma) move a reta, e os anos não são independentes entre si (série temporal, caps. 10 a 12). São pontos de partida, não resultados.

---

## 6. Experimento 5: quem recebe primeiro?

Script: `codigo/05_quando_paga.py`. Hipóteses A, B e D. Unidade: deputado × exercício (o ano do orçamento a que a emenda pertence).

**Pergunta causal.** Se o governo já não escolhe **quanto** cada deputado recebe (Lição 2.1), ainda escolhe **quando**? E usa isso para premiar quem vota com ele?

### Lição 5.1: o calendário da cota

```
ano    frac_ate_jun   frac_no_ano   dia_metade   DP do dia_metade   eleição
2015      0,000          0,004         614             72
2016      0,001          0,221         434             79             sim
2017      0,000          0,167         397             90
2018      0,357          0,473         236             97             sim
2021      0,000          0,660         291             57
2022      0,452          0,662         199             78             sim
2023      0,217          0,849         254             47
2024      0,358          0,800         224             85             sim
2025      0,037          0,814         279             43
2026      0,569          0,699         143             21             sim
```
(médias entre os deputados; 2026 ainda não fechou, por isso o dia_metade dele não se compara)

| Número | O que quer dizer |
|---|---|
| 0,004 e 0,221 | Em 2015, o 1º ano impositivo, quase nada da cota foi pago no próprio ano; em 2016, 22%. O resto virava **restos a pagar**, pagos nos anos seguintes |
| 0,800 a 0,849 | Em 2023-25, mais de 80% da cota é paga no próprio ano. O governo perdeu também boa parte do "empurrar para o ano que vem" |
| 614 → 279 | Dias, contados de 1º de janeiro, até o deputado médio receber metade do que recebeu: de 1 ano e 8 meses (2015) para 9 meses (2025) |
| 0,357 a 0,569 | Nos anos de eleição (pares), uma fatia grande é paga **até junho**. Nos anos ímpares, quase nada (0% em 2021, 4% em 2025) |
| 43 dias | O desvio-padrão do dia_metade em 2025: entre deputados, ainda há diferença de semanas a meses. É aí que sobra margem ao governo |

### Lição 5.2: a vedação eleitoral e a suspensão do STF

A Lei 9.504/1997 (art. 73, VI, a) proíbe transferências voluntárias da União a estados e municípios nos 3 meses antes da eleição, com exceções. Parte do pago no ano civil que caiu nesses 3 meses (nos anos ímpares, a mesma época do ano, para comparar):

```
ano     janela          parte do ano na janela
2020    15/08-14/11          3,8%   (eleição adiada para novembro)
2021    04/07-03/10         49,8%
2022    02/07-01/10          1,8%
2023    04/07-03/10         47,5%
2024    06/07-05/10          0,7%
2025    04/07-03/10         45,7%
2026    04/07-03/10          3,1%
```

| Número | O que quer dizer |
|---|---|
| 0,7% a 6,4% | Nos anos de eleição, quase nada é pago nos 3 meses antes do 1º turno |
| 41% a 50% | Nos anos sem eleição, a mesma época do ano recebe quase metade do pagamento |

![Calendário dos pagamentos](resultados/fig5_calendario_pagamentos.png)

A figura mostra o pago por mês, separado pelo caminho: saúde fundo a fundo (azul), Pix (laranja, a partir de 2020) e o resto (cinza). As faixas cinza são os 3 meses antes de cada eleição; a faixa vermelha, a suspensão das emendas impositivas pelo ministro Flávio Dino, do STF (14/08 a 02/12/2024). De agosto a novembro de 2024 os deputados receberam R$ 0,13 bi; em dezembro, R$ 4,26 bi. Mas a suspensão **coincide com a vedação eleitoral de 2024** (julho a outubro): só novembro é "STF puro". O desenho 6-c.1 chamava esse choque de "evento limpo"; para o pagamento, ele não é.

Para o projeto, a lição é de "tudo o mais" (cap. 1): **o calendário do dinheiro é dominado por regras** (eleição, orçamento aprovado tarde, decisão do STF), e qualquer comparação no tempo tem de tirar esse calendário antes de olhar para a política. As dummies de ano e de mês fazem isso nos experimentos 5 e 6.

### Lição 5.3: quem recebe primeiro, no mesmo ano

```
dia_metade = b0 + b1·apoio_gov + b2·na_base + b3·lider + b4·pres_comissao + dummies de ano + u

                 Temer     Bolsonaro    Lula 3
apoio_gov       -58,95      -56,56      -65,83
na_base           7,11       -7,81        1,39
lider            23,57       16,66       -8,15
pres_comissao    -4,52       -3,80       -1,16
R²               0,496       0,194       0,195
n                1443        1529         977
```
(Temer 2016-18, Bolsonaro 2020-22, Lula 3 2024-25; sem os primeiros anos de legislatura e sem 2026, que ainda não fechou)

| Número | O que quer dizer |
|---|---|
| −58,95 | No governo Temer, votar 100% com o governo em vez de 0% anda junto com receber metade da cota **59 dias antes**. Em doses menores: 10 p.p. a mais de apoio = **6 dias antes** |
| −56,56 e −65,83 | O mesmo no Bolsonaro (6 dias por 10 p.p.) e no Lula 3 (7 dias por 10 p.p.) |
| 23,57 e 16,66 | Ser líder **não** adianta a cota: no Temer e no Bolsonaro, o líder recebe até 17 a 24 dias **depois** |
| perto de zero | Estar na base ou presidir comissão muda poucos dias |

As dummies de ano comparam deputados **no mesmo exercício**: o calendário do ano (eleição, orçamento atrasado) sai da conta. O coeficiente negativo é o sinal esperado se o governo usa o momento: quem vota com ele recebe antes.

### Lição 5.4: viés de variável omitida com duas omitidas, e uma surpresa

O deputado escolhe **por onde** o dinheiro vai quando indica a emenda: saúde fundo a fundo e Pix chegam rápido; convênio demora. Acrescentando `frac_ff` e `frac_pix`:

```
                 Temer     Bolsonaro    Lula 3
apoio_gov       -45,09      -22,58      -89,46
frac_ff        -237,80     -289,24     -214,78
frac_pix                   -205,56     -221,22
R²               0,611       0,408       0,490
```

| Número | O que quer dizer |
|---|---|
| −237,80 a −289,24 | Um deputado com toda a cota na saúde fundo a fundo recebe metade dela 7 a 10 meses antes de um que não pôs nada ali |
| −56,56 → −22,58 | No Bolsonaro, mais da metade da "vantagem" de quem votava com o governo era o caminho escolhido, não o governo |
| −65,83 → −89,46 | No Lula 3 o coeficiente **cresce**: a vantagem de quem vota com o governo estava **escondida** |

A fórmula do cap. 3 vale com duas omitidas, somando os termos: b̃₁ = b̂₁ + b̂_ff·δ̃_ff + b̂_pix·δ̃_pix. No Lula 3:

```
-89,46 + (-214,8)·(-0,0885) + (-221,2)·(-0,0209) = -89,46 + 19,0 + 4,6 = -65,83   (o b1 da regressão curta)
```

Os δ̃ são negativos: no Lula 3, quem vota **menos** com o governo põe **mais** da cota nos caminhos rápidos. Como esses caminhos adiantam o pagamento (b̂ < 0), omiti-los dá viés **positivo** (Tabela 3.2: b₂ < 0 e correlação < 0). A regressão curta subestimava a vantagem dos governistas em 24 dias por 100 p.p. de apoio.

### Lição 5.5: dentro do mesmo partido

Com uma dummy por partido (além do caminho e do ano), o coeficiente de apoio_gov fica em **−61,24** no Temer, **+1,62** no Bolsonaro e **−79,16** no Lula 3.

| Número | O que quer dizer |
|---|---|
| +1,62 | No Bolsonaro, comparando deputados do **mesmo partido**, o voto não muda o momento do pagamento. A diferença era entre partidos |
| −79,16 | No Lula 3, dentro do mesmo partido, quem vota 10 p.p. mais com o governo recebe metade da cota **8 dias antes** |

Pista para B e D: no Bolsonaro, o momento do pagamento seguia a **sigla**; no Lula 3, segue o **deputado** (mesmo dentro do partido).

### Lição 5.6: antes da vedação eleitoral

Nos anos de eleição, receber até 30 de junho é o que permite a obra ou o serviço aparecer na campanha. `frac_ate_jun` com os mesmos regressores, o caminho e (onde há dois anos) dummy de ano:

```
                 Temer 2018   Bolsonaro 2020/22   Lula 3 2024/26
apoio_gov          0,0710          0,0648             0,2870
R²                 0,437           0,413              0,479
```

| Número | O que quer dizer |
|---|---|
| 0,0710 e 0,0648 | Temer e Bolsonaro: 10 p.p. a mais de apoio = **0,7 p.p.** a mais da cota paga antes de julho |
| 0,2870 | Lula 3: 10 p.p. a mais de apoio = **2,9 p.p.** a mais, quatro vezes mais |

**O limite desses números.** O apoio é do mesmo ano do pagamento. O governo pode pagar antes a quem vota com ele; o deputado pode votar com o governo porque recebeu antes; ou uma terceira coisa (a capacidade da prefeitura que ele escolhe, a área) move as duas. O desenho não separa as direções. O Experimento 6 usa a ordem no tempo para tentar.

---

## 7. Experimento 6: o dinheiro chega antes das votações apertadas?

Script: `codigo/06_pagamento_e_voto.py`. Hipóteses A, C e D. É a versão de caps. 2-3 do desenho 6-c.1 do `chamberofdeputiesBrazil`. **Votação-chave** = votação em que o governo orientou e o placar ficou a menos de 10% do quórum exigido (`margem_quorum` do P1). De 2016 a 2026 são 107 dias com votação-chave, entre 635 dias com votação orientada.

### Lição 6.1: a série diária, com uma dummy por mês

```
pago no dia (R$ mi) = b0 + b1·antes_chave + b2·depois_chave + b3·antes_vot + b4·depois_vot + b5·dia_util + dummies de mês + u

                 todos       Pix     fundo a fundo    outros
antes_chave      11,85     12,24        -0,49          0,11
depois_chave     -8,17     -3,06        -5,95          0,85
antes_vot         5,85      4,10         1,06          0,69
depois_vot        5,44      0,17         4,88          0,39
n                3940      3940         3940          3940
```
(antes_chave = 1 nos 7 dias antes de uma votação-chave; depois_chave, nos 7 dias depois; antes_vot e depois_vot, o mesmo para qualquer votação orientada; uma dummy para cada mês de cada ano)

| Número | O que quer dizer |
|---|---|
| R$ 28,8 mi | Pago médio por dia, 2016-2026, em emendas individuais de deputados |
| 11,85 | Na semana antes de uma votação-chave, paga-se **R$ 11,9 mi a mais por dia** do que nos outros dias do **mesmo mês** |
| −8,17 | Na semana depois, R$ 8,2 mi a menos |
| 12,24 | Quase tudo vem do **Pix** |
| −0,49 | O fundo a fundo da saúde não se mexe: o depósito do FNS segue o próprio calendário |

As dummies de mês fazem a comparação ser entre dias do mesmo mês. Sem elas, dezembro (muito pagamento e muita votação) e os meses de eleição contaminariam tudo. É o viés de variável omitida no tempo.

Por governo (total pago):

```
                 Temer    Bolsonaro    Lula 3
antes_chave      -5,94     -10,73      60,25
depois_chave     -1,14       7,04     -29,97
média do dia     14,8       21,4       49,0
```

O padrão "sobe antes, cai depois" é **só do Lula 3**: R$ 60 mi a mais por dia na semana antes das votações apertadas, sobre uma média de R$ 49 mi. No Temer e no Bolsonaro, o sinal é o contrário.

![Pagamento em torno das votações-chave](resultados/fig6_pagamento_em_torno_da_votacao.png)

A figura faz a conta sem regressão: para cada um dos 33 dias com votação-chave do Lula 3, pega o pago de 15 dias antes a 15 dias depois, desconta a média do mês e tira a média. Nos 7 dias antes, o total fica R$ 49 mi/dia acima da média do mês (o Pix, R$ 38 mi); nos 7 dias depois, R$ 26 mi abaixo. Dia a dia é ruidoso: o dinheiro sai em lotes.

### Lição 6.2: para quem vai o Pix da semana antes?

Composição do Pix pago no Lula 3, pelo apoio do deputado no ano:

```
grupo                               demais dias   semana antes de votação-chave
vota com o governo 80% ou mais         45,1%            46,8%
entre 50% e 80%                        18,9%            17,8%
menos de 50%                           21,6%            22,2%
não votou no ano (virou ministro...)   14,5%            13,3%
```

Se o governo usasse a semana antes para pagar **só os aliados**, a segunda coluna teria mais peso nos fiéis e menos na oposição. Não tem: a oposição recebe 22% do Pix da semana antes e 22% do resto. **O governo acelera para todos.** Isso é compatível com uma negociação **coletiva**, com o presidente da Câmara e os líderes (hipótese D), em que a liberação geral é o preço da pauta, e não com a compra de votos um a um.

### Lição 6.3: deputado × votação, com o placebo

Agora a unidade é o voto de cada deputado em cada votação (1,13 milhão de linhas, 2.875 votações, 1.229 deputados). x = quanto o deputado recebeu nos 30 dias **antes** da votação (R$ mi). 56,7% dos votos têm algum pagamento nos 30 dias antes; a média é R$ 1,58 mi.

```
seguiu_gov = b0 + b1·pago_antes + ... + u        (modelo de probabilidade linear)

                 (1) simples   (2) +base   (3) +votação   (4) +deputado   (5) placebo
pago_antes         -0,0042      -0,0052       0,0003        -0,0002
pago_depois                                                                 -0,0007
na_base                          0,1817       0,2461         0,2140          0,2141
```

| Número | O que quer dizer |
|---|---|
| −0,0052 | Cada R$ 1 mi recebido nos 30 dias antes anda junto com **0,5 p.p. a menos** de probabilidade de votar com o governo. O sinal errado vem de **quando** se paga (dezembro, véspera de eleição), que coincide com votações diferentes |
| 0,0003 | Com uma dummy por votação (3), a comparação é entre deputados **na mesma votação**: zero |
| −0,0002 | Com dummies de votação e de deputado (4), o deputado é comparado com ele mesmo em outras votações: zero |
| −0,0007 | O **placebo** (5): o pago **depois** da votação, que não pode ter causado o voto. Também zero |

Como ler o placebo: se o pago depois "explicasse" o voto tanto quanto o pago antes, o que aparece seria **seleção** (o governo paga quem já vota com ele), não troca. Aqui os dois são zero: no nível do deputado, receber nos 30 dias antes não anda junto com votar mais com o governo.

### Lição 6.4: o atalho de FWL com milhares de dummies

Com 2.875 votações e 1.229 deputados, a regressão (4) teria mais de 4 mil dummies num milhão de linhas. O atalho do cap. 3 (parcialização): tirar de y e de x a média de cada votação, depois a de cada deputado, repetir até nada mudar, e regredir resíduo em resíduo. Conferido numa amostra menor (votações-chave do Lula 3, 43 + 638 dummies): as dummies dão −0,000106 e o atalho dá **−0,000106**. Mesmo número. A função é `comum.tirar_medias`.

### Lição 6.5: por governo, só votações-chave, Pix separado

Todas as colunas com dummies de votação e de deputado; coeficientes por R$ 1 mi:

```
                 Temer          Bolsonaro            Lula 3
              todas  chave    todas   chave     todas    chave
pix_antes                    0,0024  0,0065   -0,0008  -0,0006
outros_antes  0,0013 -0,0067  0,0011 -0,0035    0,0018   0,0001
pix_depois                  -0,0001  0,0021   -0,0001   0,0006
outros_depois 0,0022  0,0081 -0,0002 -0,0040   -0,0011   0,0003
```

Todos os coeficientes ficam abaixo de 1 p.p. por R$ 1 mi, e os placebos ("depois") têm o mesmo tamanho dos "antes". No Lula 3, nas votações-chave, R$ 1 mi de Pix nos 30 dias antes = −0,06 p.p. O Pix **sobe** antes das votações apertadas (6.1), mas **não separa** quem vota com o governo de quem não vota.

### Lição 6.6: os "indecisos"

O desenho 6-c.1 espera o efeito concentrado em quem pode mudar de lado. Indecisos = deputados que, **no ano anterior**, votaram com o governo entre 30% e 70% das vezes (usar o ano anterior evita que o próprio voto defina o grupo). São 221.608 votos de 580 deputados. pago_antes = **+0,0006** (0,06 p.p. por R$ 1 mi), placebo = −0,0002. Também zero.

### Lição 6.7: e quando o pagamento parou?

```
fase                          votações   apoio   fração de votações-chave   pago nos 30 dias antes (R$ mi)
1 antes (fev-ago/2024)           103     0,709           0,110                       3,72
2 suspenso (ago-dez/2024)         76     0,766           0,054                       0,04
3 depois (dez/2024-jul/2025)     191     0,685           0,040                       2,23
```

Sem pagamento nenhum, o apoio médio **não caiu** (76,6% contra 70,9% antes e 68,5% depois). Mas "tudo o mais" não ficou constante: era campanha municipal, e a pauta mudou (metade das votações-chave). A taxa de apoio depende do que se vota. O desenho certo para esse choque é o de diferenças em diferenças (cap. 13), comparando deputados que dependiam mais e menos do pagamento.

### O que o Experimento 6 diz, junto com o 5

- **No agregado**, o governo Lula 3 concentra o pagamento (sobretudo o Pix) na semana antes das votações apertadas.
- **No indivíduo**, quem recebe naquela semana não vota diferente, e o pagamento vai para aliados e oposição na mesma proporção.
- **No ano**, quem vota mais com o governo recebe a cota algumas semanas antes (Experimento 5), mas sem a ordem no tempo isso pode ser o governo pagando os fiéis ou os fiéis votando porque receberam.

Juntas, as três peças são compatíveis com o momento do pagamento usado como **moeda coletiva** (liberar para a Casa inteira antes da pauta importante, negociado com a Presidência e os líderes) mais do que como compra individual de votos. É uma pista para D e contra a versão mais simples de A. Ainda sem inferência (cap. 4) nem desenho causal.

---

## 8. O que os dados ainda não deixam fazer

| Lacuna | Afeta | Como resolver |
|---|---|---|
| Emendas de comissão (RP-8) e de relator (RP-9) sem data de pagamento no gold | Experimento 6 só vê a cota individual; a moeda discricionária fica de fora do "quando" | O SIGA traz o pago por emenda, não a data. Ligar as notas de empenho do SIGA às ordens bancárias do Portal, como o gold já faz para as individuais |
| Parte paga em várias vezes entra na data do 1º pagamento | 7% do valor; atrasa um pouco o pago "verdadeiro" | O gold tem `dt_ultimo_pagamento`; repartir o valor entre as datas exigiria as ordens bancárias uma a uma |
| TransfereGov parou de publicar em jun./2026 | Pix de 2026 depois de junho | O gold já completa com o pago do SIGA e a data da ordem bancária do Portal; conferir quando a API nova estiver no pipeline |
| Lista de apoiadores do RP-9 incompleta e sem valor | Experimentos 2 e 3 (erro de medida no x) | Não há fonte melhor publicada. Usar como "apoiou ou não" e tratar o erro (cap. 9) |
| Pedidos de RP-8 em valor só para a saúde, 2025-2026 | Lição 3.4 | Procurar o equivalente nos outros ministérios |
| Sem emendas antes de 2015 | Não há "antes" da EC 86 para as emendas | SIOP/SIGA de 2008-2014 |
| RP-7 de 2015-2016 e RP-8 antes de 2020 zerados no gold | Experimento 4 | Conferir a extração do SIGA |
| Votação-chave só pela margem do placar | Experimento 6 | Marcar as votações de interesse do governo (MPs, PECs, LDO/LOA) e a pivotalidade por pontos ideais |
| Sem ideologia do deputado | Variável omitida em todos | Pontos ideais estimados com votações anteriores (o 6-c.1 já prevê) |
| RP-2 (gasto discricionário dos ministérios do partido) | Hipótese C | `despesa_rp_mes` previsto no `chamberofdeputiesBrazil` (L6) |

---

## 9. O que aprendemos e os próximos passos

**Sobre o método (caps. 2 e 3):**

- Com x binário, a regressão simples é uma diferença de médias (Experimentos 1 e 2.6).
- O viés de variável omitida tem sinal previsível, e a fórmula vale com várias omitidas somando os termos (Lição 5.4). No Experimento 1, omitir a base fazia a EC 86 parecer reduzir o apoio; no 2, escondia metade da associação entre pagamento e voto; no 5, omitir o caminho do dinheiro escondia parte da vantagem dos governistas no Lula 3.
- Antes de regredir, olhe se o x varia: a inclinação é cov ÷ var, e a fração empenhada deixou de variar.
- Um choque que atinge todos ao mesmo tempo é colinear com a troca de governo. Comparar antes e depois não identifica o efeito da regra.
- A regressão múltipla compara usando só a variação que sobra depois dos controles (parcialização). Com milhares de dummies, tirar a média de cada grupo é o mesmo que pôr as dummies (Lição 6.4).
- Um **placebo** (o pagamento depois do voto) separa troca de seleção sem nenhuma ferramenta nova: é a mesma regressão com outro x.
- No tempo, o calendário (eleição, dezembro, STF) é a primeira variável omitida. Dummies de ano e de mês tiram esse calendário da conta.

**Sobre a pergunta (pistas, não resultados):**

- **A.** O apoio médio não caiu de forma clara com a EC 86, depois de considerar a base. A impositividade "pegou" no **quanto** (cota igual, quase toda empenhada) e em boa parte do **quando** (mais de 80% pago no próprio ano desde 2023). Mesmo sem pagamento algum (suspensão do STF em 2024), o apoio não caiu, com a ressalva da pauta.
- **B.** O que sobrou ao governo é o ritmo. No ano, quem vota mais com o governo recebe a cota algumas semanas antes, e no Lula 3 isso vale dentro do mesmo partido (no Bolsonaro, seguia a sigla). Antes da vedação eleitoral, a vantagem dos governistas no Lula 3 é quatro vezes a dos governos anteriores.
- **C.** As moedas se substituem: Bolsonaro trocou pastas por RP-9 (57% das emendas em 2020); com o fim do RP-9, parte virou RP-8 e parte virou emenda impositiva, e as pastas voltaram.
- **D.** Líderes entram mais nas moedas discricionárias (+12 p.p. na lista do RP-9 e do RP-8) e, na saúde, pedem R$ 34 milhões a mais de RP-8 que um deputado comum. Na cota individual, ser líder não adianta nada. No Lula 3, o governo acelera o Pix antes das votações apertadas **para todos**, o que combina com negociação coletiva via Presidência e líderes.

**O que os próximos capítulos da trilha trazem para o projeto:**

| Capítulo | Para quê |
|---|---|
| 4 | Erros-padrão e testes: saber quais diferenças acima são maiores que o ruído. No Experimento 6, os erros-padrão precisam ser agrupados por votação e por deputado |
| 7 | Dummies e interações: testar se o coeficiente da fração paga, do dia_metade ou da base **mudou** depois de cada choque (dose × pós); modelo de probabilidade linear |
| 9 | Erro de medida (apoiadores do RP-9) e proxies (ideologia) |
| 13 e 14 | Efeitos fixos de deputado e de votação (o Experimento 6 já usa, pelo atalho) e diferenças em diferenças para a suspensão do STF |
| 15 | Variáveis instrumentais, se aparecer algo que mude o ritmo de pagamento sem mudar o voto (por exemplo, impedimentos técnicos da prefeitura) |

---

## 10. Exercícios

Tente em Python antes de abrir a resposta. Carregue o painel com `import pandas as pd; d = pd.read_parquet("dados/painel_deputado_ano.parquet")` e, para a fração paga, `d["exec_pag"] = d.pago_mi / d.autorizado_mi`.

**1.** Refaça o Experimento 1 só com 2011 a 2018 (Dilma 1, Dilma 2 e Temer). O b1 de `pos_ec86` na regressão simples fica maior ou menor que −0,036? Por quê?

<details><summary>Resposta</summary>

O b1 vira **+0,022**: em 2011-2018, o apoio médio depois de 2015 é 2,2 p.p. **maior** que antes. O sinal se inverte só por mudar a janela. A comparação passa a ser Dilma 1 contra Dilma 2 e Temer, e o apoio alto no governo Temer pesa mais que a crise de 2015. É mais uma prova de que a dummy de período mede a troca de governo, não a regra. Código: `comum.mqo("apoio_gov ~ pos_ec86", d[d.ano.between(2011, 2018)])`.
</details>

**2.** No Experimento 2, regrida o apoio na fração **empenhada** (`exec_emp`) só para 2019 a 2025. Compare o desvio-padrão de `exec_emp` com o de `exec_pag` nesses anos. Por que o resultado com `exec_emp` diz pouco?

<details><summary>Resposta</summary>

Em 2019-2025, `exec_emp` tem desvio-padrão de 0,044 e `exec_pag`, de 0,095. A regressão simples dá b1 = 0,52 com `exec_emp` e 0,23 com `exec_pag`, os dois com R² de 0,008. O coeficiente de `exec_emp` parece maior, mas vem de pouca gente: só 4,9% dos deputados tiveram menos de 90% da cota empenhada, por motivos que podem ser técnicos (um impedimento da prefeitura, por exemplo). É a fórmula b̂₁ = cov ÷ var: com var(x) pequena, um pouco de covariância vira uma inclinação grande e instável. No cap. 3 isso aparece na variância do estimador, que tem a soma dos quadrados de x (SQT) no denominador.
</details>

**3.** Calcule à mão o viés da Lição 2.3: regrida `na_base` em `exec_pag`, multiplique a inclinação pelo coeficiente de `na_base` da regressão `apoio_gov ~ exec_pag + na_base` e confira se b1 simples = b1 múltipla + b2·δ.

<details><summary>Resposta</summary>

`delta = comum.mqo("na_base ~ exec_pag", d).params["exec_pag"]`. A identidade vale exatamente para a regressão com só esses dois regressores (sem os cargos), como na Lição 1.3. O δ é negativo, e o b2 positivo, por isso b1 simples < b1 múltipla.
</details>

**4.** (Sem código.) Na Lição 3.2, por que não podemos ler o coeficiente de `apoio_gov` como "o governo paga primeiro a quem vota com ele"? Escreva duas outras histórias que geram o mesmo coeficiente positivo.

<details><summary>Resposta</summary>

(a) Deputados governistas indicam municípios governados por aliados, que executam mais rápido e têm menos impedimento técnico (a capacidade da prefeitura é a variável omitida). (b) Deputados mais experientes votam mais com o governo e também sabem acelerar a execução (experiência omitida). (c) O pagamento vem antes e muda o voto: a direção oposta à da pergunta do Experimento 3.
</details>

**5.** (Sem código.) Pense no experimento ideal do cap. 1 para a hipótese C. Que dado do mundo real chega mais perto dele?

<details><summary>Resposta</summary>

O ideal seria sortear quais governos podem usar RP-9 e quais não. O mais perto disso é o fim do RP-9 por decisão do STF (dez./2022), que veio de fora do jogo entre governo e Congresso. Comparar deputados que apoiavam muito RP-9 com os que apoiavam pouco, antes e depois, é uma diferença em diferenças (cap. 13). O problema: a troca de governo aconteceu 12 dias depois.
</details>

**6.** No Experimento 6, refaça a coluna (4) da Lição 6.3 com janelas de 7, 15 e 60 dias em vez de 30. O resultado muda? Dica: `e6.somas_na_janela(v, p2, 7)`, carregando o script com `importlib`.

<details><summary>Resposta</summary>

Com 7 dias: pago_antes = −0,0023 (−0,23 p.p. por R$ 1 mi) e placebo −0,0004; com 15 dias, −0,0010 e +0,0002; com 60, −0,0001 e −0,0008. Todos perto de zero, e o "antes" nunca é maior que o "depois" de forma consistente. Repare que o coeficiente por R$ 1 mi cresce em módulo quando a janela encurta: R$ 1 mi em 7 dias é uma dose bem maior que R$ 1 mi em 60 (a média recebida na janela vai de R$ 0,5 mi, com 7 dias, a R$ 2,9 mi, com 60). Compare sempre o coeficiente com o tamanho típico do x.
</details>

**7.** Na Lição 5.3, rode a regressão do Lula 3 (2024-2025) **sem** as dummies de ano. O coeficiente de apoio_gov fica maior ou menor em módulo? Explique com a fórmula do viés.

<details><summary>Resposta</summary>

Sem as dummies, o coeficiente vai de −65,8 para **−74,2** dias. Em 2025 o apoio médio foi menor (0,67 contra 0,73 em 2024) e a cota chegou mais tarde para todo mundo (dia_metade médio de 279 contra 224), porque 2024 era ano de eleição e o orçamento de 2025 saiu tarde. A dummy de 2025 omitida tem b₂ > 0 (atrasa) e anda contra o apoio (δ < 0): o viés é negativo, e a regressão sem dummies atribui ao voto uma parte do calendário do ano.
</details>

**8.** (Sem código.) Na Lição 6.2 o Pix da semana antes vai para todos os grupos na mesma proporção. Escreva uma história em que, mesmo assim, o pagamento compra votos. Que dado ajudaria a separar essa história da "negociação coletiva"?

<details><summary>Resposta</summary>

Uma história: o governo libera para todos porque não consegue discriminar (a cota é impositiva e a Presidência da Câmara cobra a liberação geral), mas os votos que ele precisa vêm dos indecisos, que respondem mais ao dinheiro. Nesse caso o efeito apareceria só entre os indecisos, mas a Lição 6.6 não o encontra. Outra: o pagamento compra o voto do **líder**, que entrega a bancada; o voto de cada deputado segue o líder, não o próprio pagamento. Para separar: a orientação dos líderes em cada votação (já no P1, `orientacao_partido`) e o pagamento aos próprios líderes antes das votações, com o voto das bancadas que eles conduzem.
</details>
