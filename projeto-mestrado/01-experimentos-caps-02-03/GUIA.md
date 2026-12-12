# Primeiros experimentos do projeto de mestrado: emendas e gestão de coalizão (caps. 2 e 3)

Este guia aplica o que os capítulos 2 e 3 do Wooldridge ensinam (regressão simples, regressão múltipla, viés de variável omitida e parcialização) à pergunta do mestrado: **a impositividade e a cota fixa das emendas afetaram a gestão de coalizão do governo?**

Os experimentos são **exploratórios**. Eles servem para treinar o método nos nossos dados e para ver onde a pergunta é difícil, não para concluir. Dois limites valem para tudo o que segue:

1. **Sem inferência.** Os capítulos 2 e 3 não ensinam erros-padrão, testes nem intervalos de confiança (isso é o cap. 4). Uma diferença de 1 ponto percentual pode ser puro ruído. Nenhum número aqui é "significativo" ou "não significativo".
2. **Correlação, não efeito.** Nenhum desenho abaixo isola um efeito causal. O guia diz, em cada caso, por que não.

**Fontes.** As votações, os gabinetes e os cargos vêm do `chamberofdeputiesBrazil`. As emendas vêm do **gold do `emendas-parlamentares`** (bucket `gs://dados-emendas-parlamentares/data/gold`): autorizado, empenhado e pago de cada emenda pelo SIGA Brasil (`emendas/dim_emenda`), a ligação autor → deputado (`emendas/ponte_autor_ano`) e os apoiadores das emendas de relator e de comissão (`emendas/ponte_emenda_apoiador`).

> **Versão anterior.** A primeira versão deste guia (PR #7) usou o bronze de empenhos que está no `chamberofdeputiesBrazil`, porque a sessão ainda não tinha acesso ao bucket. Aquele bronze cobria menos da metade do empenhado e não tinha o RP-9. Com o gold, os Experimentos 2, 3 e 4 mudaram de x e de conclusão; o Experimento 1 não usa emendas e ficou igual.

As hipóteses que o projeto quer testar:

| | Hipótese | Experimento |
|---|---|---|
| A | O governo ficou mais fraco: menos apoio nas votações de seu interesse | 1 e 2 |
| B | Mudou **com quem** o governo negocia | 2 e 3 |
| C | As **outras moedas** (pastas, RP-8, RP-9) ganharam peso | 2 e 4 |
| D | O governo passou a depender mais de **líderes e caciques** | 3 |

## Como rodar

```bash
# 1. o chamberofdeputiesBrazil precisa estar clonado ao lado do econometria (ou aponte CHAMBER_DIR)
# 2. acesso ao gold: variável GCS_SA_KEY_JSON com o JSON da conta de serviço só de leitura
#    (ou GOLD_DIR apontando para uma cópia local das tabelas)
pip install -r requirements.txt
cd projeto-mestrado/01-experimentos-caps-02-03
python codigo/rodar_tudo.py      # baixa as tabelas do gold, monta o painel e roda os quatro experimentos
```

As tabelas do gold ficam em `dados/gold/` (fora do Git). A saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt). Cada resultado vem seguido de linhas `->` com a leitura do número.

## Sumário

1. [Os dados: o painel deputado × ano](#1-os-dados-o-painel-deputado--ano)
2. [Experimento 1: o apoio caiu depois da EC 86?](#2-experimento-1-o-apoio-caiu-depois-da-ec-86)
3. [Experimento 2: mais emendas pagas, mais apoio?](#3-experimento-2-mais-emendas-pagas-mais-apoio)
4. [Experimento 3: para quem vai o dinheiro?](#4-experimento-3-para-quem-vai-o-dinheiro)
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
| `autorizado_mi`, `emendas_mi`, `pago_mi` | Autorizado (dotação), empenhado e pago das emendas individuais (RP-6) do deputado no exercício | R$ milhões correntes | gold `emendas/dim_emenda` (SIGA), 2015 em diante |
| `exec_emp`, `exec_pag` | Empenhado ÷ autorizado e pago ÷ autorizado: a fração da cota que o governo empenhou e pagou no ano | 0 a 1 | idem |
| `apoios_rp9`, `apoios_rp8` | Quantas emendas de relator (2020-2022) ou de comissão (2023-2026) o deputado apoiou | contagem | gold `emendas/ponte_emenda_apoiador` |

Duas observações sobre as emendas:

- **A ligação autor → deputado é a do gold** (`ponte_autor_ano`): código de autor de 4 dígitos × exercício → `deputado_id`. **81,0%** do empenhado RP-6 fica ligado a um deputado federal; os outros 19% são de senadores, que não estão na Câmara.
- **A emenda paga no ano t foi apresentada em t-1**, por quem era deputado então. No primeiro ano de cada legislatura (2015, 2019, 2023), os estreantes não têm emenda. Por isso esses anos saem de algumas regressões.

Os apoiadores de RP-8 e RP-9 vêm sem valor: a fonte registra quem pediu, mas uma emenda tem vários pedidos e somar o dinheiro por apoiador contaria o mesmo real várias vezes. Usamos a contagem, ou se o deputado apoiou alguma (0 ou 1).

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
frac_paga        0,0660    0,3663      0,2287
na_base          0,2734    0,2541      0,2788
lider            0,0709   -0,0260      0,1227
R²               0,400     0,096       0,310
```

| Número | O que quer dizer |
|---|---|
| 0,0660 | No governo Temer, 10 pontos a mais da cota paga andam junto com **0,7 p.p.** de apoio |
| 0,3663 | No Bolsonaro, **3,7 p.p.** |
| 0,2287 | No Lula 3, **2,3 p.p.** |
| 0,25 a 0,28 | O peso de estar na base é quase o mesmo nos três governos |

A associação entre ritmo de pagamento e voto é maior depois de 2019 do que no governo Temer, quando a fração paga ainda variava mais. Se isso sobreviver aos testes do cap. 4 e aos efeitos fixos dos caps. 13-14, é uma pista para a hipótese B: com o volume fixo, o governo passou a usar o **momento** do pagamento para premiar o voto individual. Sem erros-padrão, ainda não sabemos se as diferenças entre colunas são maiores que o ruído.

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
2016   0,691   0,127   0,184
2018   0,857   0,109   0,127
2020   0,880   0,104   0,119
2022   0,949   0,080   0,084
2023   0,963   0,058   0,060
2025   0,921   0,101   0,109
2026   0,676   0,202   0,299
```

| Número | O que quer dizer |
|---|---|
| 0,184 | Coeficiente de variação (DP ÷ média) de 2016: a fração paga do deputado típico fica 18% acima ou abaixo da média |
| 0,15 → 0,10 → 0,09 | Médias de 2016-18, 2020-22 e 2023-25. A desigualdade **cai**: quase todos recebem quase tudo dentro do ano |
| 0,299 | 2026 ainda está em curso, com o pagamento acontecendo; a fração paga é menor e mais desigual |

### Lição 3.2: a mesma regressão em três governos

```
frac_paga = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + dummies de ano + u

                 Temer    Bolsonaro    Lula 3
na_base          0,0074    0,0070     -0,0013
lider            0,0010   -0,0044      0,0137
pres_comissao    0,0098    0,0073      0,0130
apoio_gov        0,0357    0,0463      0,0884
R²               0,295     0,108       0,453
```

| Número | O que quer dizer |
|---|---|
| 0,0357 | No governo Temer, votar 100% com o governo em vez de 0% anda junto com **3,6 p.p.** a mais da cota paga no ano |
| 0,0463 | No Bolsonaro, 4,6 p.p. |
| 0,0884 | No Lula 3, 8,8 p.p. Mas sem 2026 o coeficiente vira **−0,3 p.p.** e o R² cai para 0,024 |
| perto de zero | Estar na base, ser líder ou presidir comissão quase não muda a fração paga, com o voto constante |

A coluna do Lula 3 vem quase toda de 2026: até a data da extração, quem vota com o governo tinha recebido uma fração maior da cota no ano eleitoral. Isso aponta para o canal do **momento** do pagamento (desenho 6-c.1), que uma fração anual mal capta. Para medi-lo direito é preciso a data de cada pagamento, que o gold tem (seção 6).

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

## 6. O que os dados ainda não deixam fazer

| Lacuna | Afeta | Como resolver |
|---|---|---|
| Fração paga anual, sem a data de cada pagamento | Experimentos 2 e 3; o canal do momento (6-c.1) | O gold já tem datas de pagamento por parte da indicação (`fato_parte.dt_primeiro_pagamento` e `dt_ultimo_pagamento`). Próximo passo: painel deputado × semana em torno das votações |
| Lista de apoiadores do RP-9 incompleta e sem valor | Experimentos 2 e 3 (erro de medida no x) | Não há fonte melhor publicada. Usar como "apoiou ou não" e tratar o erro (cap. 9) |
| Sem emendas antes de 2015 | Não há "antes" da EC 86 para as emendas | SIOP/SIGA de 2008-2014 |
| RP-7 de 2015-2016 e RP-8 antes de 2020 zerados no gold | Experimento 4 | Conferir a extração do SIGA |
| Sem ideologia do deputado | Variável omitida em todos | Pontos ideais estimados com votações anteriores (o 6-c.1 já prevê) |
| RP-2 (gasto discricionário dos ministérios do partido) | Hipótese C | `despesa_rp_mes` previsto no `chamberofdeputiesBrazil` (L6) |

---

## 7. O que aprendemos e os próximos passos

**Sobre o método (caps. 2 e 3):**

- Com x binário, a regressão simples é uma diferença de médias (Experimentos 1 e 2.6).
- O viés de variável omitida tem sinal previsível. No Experimento 1, omitir a base fazia a EC 86 parecer reduzir o apoio; no Experimento 2, omitir a base escondia metade da associação entre pagamento e voto.
- Antes de regredir, olhe se o x varia: a inclinação é cov ÷ var, e a fração empenhada deixou de variar.
- Um choque que atinge todos ao mesmo tempo é colinear com a troca de governo. Comparar antes e depois não identifica o efeito da regra.
- A regressão múltipla compara usando só a variação que sobra depois dos controles (parcialização).

**Sobre a pergunta (pistas, não resultados):**

- **A.** O apoio médio não caiu de forma clara com a EC 86, depois de considerar a base. Mas a impositividade "pegou": desde 2018, quase toda a cota é empenhada para todos, e desde 2019 a cota é idêntica. O governo perdeu a decisão sobre quanto cada um recebe.
- **B.** O que sobrou ao governo é o ritmo. A associação entre fração paga e voto é maior com Bolsonaro e Lula 3 do que com Temer, e em 2026 quem vota com o governo tinha recebido mais cedo. Entrar no RP-8 é previsto pelo voto do deputado, não pelo partido estar na base.
- **C.** As moedas se substituem: Bolsonaro trocou pastas por RP-9 (57% das emendas em 2020); com o fim do RP-9, parte virou RP-8 e parte virou emenda impositiva, e as pastas voltaram.
- **D.** Líderes e presidentes de comissão entram mais nas moedas discricionárias (+12 p.p. e +7 a 11 p.p.), com peso parecido no RP-9 e no RP-8. Líderes votam mais com o governo, mas quando o partido diverge seguem o partido.

**O que os próximos capítulos da trilha trazem para o projeto:**

| Capítulo | Para quê |
|---|---|
| 4 | Erros-padrão e testes: saber quais diferenças acima são maiores que o ruído |
| 7 | Dummies e interações: testar se o coeficiente da fração paga ou da base **mudou** depois de cada choque (dose × pós); modelo de probabilidade linear |
| 9 | Erro de medida (apoiadores do RP-9) e proxies (ideologia) |
| 13 e 14 | Efeitos fixos de deputado e de votação: comparar o deputado com ele mesmo, que é o núcleo dos desenhos 4-c.1 e 6-c.1 |
| 15 | Variáveis instrumentais, se aparecer algo que mude o ritmo de pagamento sem mudar o voto (por exemplo, impedimentos técnicos da prefeitura) |

---

## 8. Exercícios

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
