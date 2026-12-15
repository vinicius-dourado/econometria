# Inferência no projeto de mestrado: testes, intervalos e erros-padrão (cap. 4)

Este guia ensina o capítulo 4 do Wooldridge (*Análise de regressão múltipla: inferência*) com os dados do mestrado. A pergunta continua a mesma: **a impositividade e a cota fixa das emendas afetaram a gestão de coalizão do governo?**

Nos capítulos 2 e 3 (pasta [`01-experimentos-caps-02-03`](../01-experimentos-caps-02-03/GUIA.md)) aprendemos a **estimar**: cada experimento deu coeficientes, e cada coeficiente foi lido com a sua unidade. Mas lá ficou um aviso em todas as páginas: *sem inferência, uma diferença de 1 ponto percentual pode ser puro ruído*. O capítulo 4 resolve isso. Ele ensina a responder: **esse número é grande demais para ser acaso?** E: **que valores do efeito verdadeiro são compatíveis com os dados?**

O guia faz três coisas:

1. Ensina cada seção do cap. 4 (4.1 a 4.6) com os modelos da pasta 01, passo a passo.
2. Vai **um passo além do capítulo**: mostra que o erro-padrão "do livro" (o do cap. 4) está errado para boa parte dos nossos dados, e como corrigi-lo. Isso antecipa os caps. 8, 12 e 13-14, mas é indispensável aqui.
3. Termina com um **quadro do que sobrevive**: cada achado da pasta 01, com o erro-padrão adequado e um veredito.

A parte sobre **como melhorar o desenho da pesquisa** com o que aprendemos até aqui está num arquivo separado: [DESENHO.md](DESENHO.md). E o [METODOS.md](METODOS.md) passa por cada método clássico (efeitos fixos, diferenças em diferenças, estudo de evento, regressão descontínua, variáveis instrumentais...) e diz que portas os nossos dados abrem ou fecham, incluindo comparações como Dilma 2 × Temer.

**Fontes.** As mesmas da pasta 01: votações, gabinetes e cargos do `chamberofdeputiesBrazil`; emendas do gold do `emendas-parlamentares` (bucket `gs://dados-emendas-parlamentares/data/gold`, versão de 14/12/2026). Conferido em 15/12/2026: o gold no bucket é o mesmo usado no PR #9 (mesmos arquivos, gerados em 14/12 depois da carga do TransfereGov corrigido, que já traz os pagamentos do Pix de novembro e dezembro de 2026 pela API nova). Por isso todos os números da pasta 01 continuam valendo, e este guia parte deles.

As hipóteses do projeto:

| | Hipótese | Onde aparece aqui |
|---|---|---|
| A | O governo ficou mais fraco: menos apoio nas votações de seu interesse | 2.1, 4.3, 5.3, 6.5, 6.6 |
| B | Mudou **com quem** o governo negocia | 4.2, 5.2, 6.3 |
| C | As **outras moedas** (pastas, RP-8, RP-9) ganharam peso | 2.4, 6.4 |
| D | O governo passou a depender mais de **líderes e caciques** | 3.5, 4.1, 6.4 |

## Como rodar

```bash
# mesmos pré-requisitos da pasta 01: chamberofdeputiesBrazil clonado ao lado (ou CHAMBER_DIR)
# e acesso ao gold (GCS_SA_KEY_JSON com a conta de serviço só de leitura, ou GOLD_DIR)
pip install -r requirements.txt
cd projeto-mestrado/02-inferencia-cap-04
python codigo/rodar_tudo.py    # monta o painel da pasta 01 e roda os sete experimentos (cerca de 1 minuto)
```

Os scripts reusam o `comum.py` e os dados da pasta 01 (`../01-experimentos-caps-02-03/dados/`). A saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt); cada resultado vem seguido de linhas `->` com a leitura do número.

## Sumário

1. [Do cap. 3 ao cap. 4: o b̂ é uma variável aleatória](#1-do-cap-3-ao-cap-4-o-b̂-é-uma-variável-aleatória)
2. [O teste t](#2-o-teste-t)
3. [Intervalos de confiança](#3-intervalos-de-confiança)
4. [Testar uma combinação de parâmetros](#4-testar-uma-combinação-de-parâmetros)
5. [O teste F](#5-o-teste-f)
6. [Além do cap. 4: o erro-padrão serve para os nossos dados?](#6-além-do-cap-4-o-erro-padrão-serve-para-os-nossos-dados)
7. [Relatar os resultados](#7-relatar-os-resultados)
8. [O que aprendemos](#8-o-que-aprendemos)
9. [Exercícios](#9-exercícios)
10. [Glossário português-inglês](#10-glossário-português-inglês)
11. [Mapa: este guia × o livro](#11-mapa-este-guia--o-livro)

---

## 1. Do cap. 3 ao cap. 4: o b̂ é uma variável aleatória

Script: `codigo/01_distribuicao_amostral.py`. Livro: seção 4.1.

A ideia central do capítulo: **o coeficiente estimado b̂ depende da amostra**. Outra amostra (outros deputados, outros anos, outras votações) daria outro b̂. Então b̂ é uma variável aleatória, com uma distribuição: a **distribuição amostral**. O cap. 3 já mostrou a média dessa distribuição (sob as hipóteses RLM.1 a RLM.4, a média é o b verdadeiro: o MQO é não viesado) e a variância (sob RLM.5, a fórmula com σ², SQT e R²ⱼ). O cap. 4 acrescenta a **forma**.

Para isso, o livro acrescenta a hipótese **RLM.6 (normalidade)**: o erro u é independente dos x e tem distribuição normal com média zero e variância σ². RLM.1 a RLM.6 juntas formam o **modelo linear clássico (MLC)**. Sob o MLC:

- b̂ⱼ tem distribuição normal;
- (b̂ⱼ − bⱼ) / ep(b̂ⱼ) tem distribuição **t de Student com n − k − 1 graus de liberdade**, em que ep é o **erro-padrão** (a estimativa do desvio-padrão de b̂ⱼ, com σ trocado por σ̂).

Toda a inferência do capítulo sai desse resultado.

### Lição 1.1: os resíduos parecem normais?

Usamos o modelo da Lição 2.3 da pasta 01: `apoio_gov = b0 + b1·frac_paga + b2·na_base + b3·lider + b4·pres_comissao + dummies de ano + u`, deputado × ano, 2015-2026.

| Número | O que quer dizer |
|---|---|
| n = 5.569; k = 15; gl = 5.553 | 5.569 deputados-ano; 15 regressores (4 variáveis e 11 dummies de ano); graus de liberdade n − k − 1 |
| σ̂ = 0,2046 | O erro-padrão da regressão: o apoio de um deputado típico fica uns 20 p.p. acima ou abaixo do previsto |
| assimetria = −0,68 | A distribuição dos resíduos é torta para a esquerda (normal: 0). Há uma cauda de deputados que votam muito menos com o governo do que o modelo prevê |
| curtose = 2,94 | O "peso das caudas" é quase o da normal (3) |
| 4,9% dos resíduos além de 2σ̂ | Na normal seriam 4,6%: as caudas não são mais pesadas que as da normal |

![Resíduos e normal](resultados/fig1_residuos_normal.png)

**Leitura.** RLM.6 não vale, e nem poderia: `apoio_gov` vai de 0 a 1, e uma variável limitada não tem erro normal. Isso invalida o cap. 4? Não, por um motivo que o **cap. 5** prova: com n grande, a estatística t fica muito perto da distribuição t (ou da normal) **mesmo sem normalidade** (teorema central do limite). Com 5.569 observações, estamos protegidos. Com n = 12 (o apoio médio por ano, Experimento 4 da pasta 01), não estaríamos.

### Lição 1.2: a distribuição de b̂ quando o b verdadeiro é zero

Como ver uma distribuição amostral se só temos uma amostra? Um truque: **embaralhar** `frac_paga` entre os deputados do mesmo ano. Isso destrói qualquer relação entre frac_paga e o apoio (o b verdadeiro vira zero) e mantém todo o resto. Repetimos 2.000 vezes e olhamos os 2.000 b̂.

| Número | O que quer dizer |
|---|---|
| média dos b̂ = −0,0006 | Centrada no zero, o b verdadeiro dos dados embaralhados: o MQO é não viesado |
| desvio-padrão dos b̂ = 0,0243 | Quanto o b̂ varia de amostra para amostra. O erro-padrão calculado com a amostra real é 0,0244: **a fórmula acerta** |
| 4,9% dos sorteios com \|t\| > 1,96 | A regra "rejeite H0 se \|t\| > 1,96" erra em 5% das vezes quando H0 é verdadeira. Esse é o **nível de significância** (a probabilidade de um **erro tipo I**) |
| t observado = 8,03; maior \|t\| nos sorteios = 3,58 | O t dos dados reais está muito além de todos os 2.000 sorteios. Se frac_paga não tivesse relação com o apoio, um t de 8 seria praticamente impossível |

![Distribuição de t sob H0](resultados/fig2_distribuicao_t.png)

Esse embaralhamento é um **teste de permutação**. Ele não está no livro, mas mostra, sem fórmulas, o que o valor-p mede. Um alerta, que volta no Experimento 6: o sorteio trata os deputados-ano como independentes, e a fórmula do cap. 4 também. O mesmo deputado aparece em vários anos. Quando se leva isso em conta, o erro-padrão cresce.

---

## 2. O teste t

Script: `codigo/02_teste_t.py`. Livro: seção 4.2.

Para testar a **hipótese nula** H0: bⱼ = a, calcula-se

  **t = (b̂ⱼ − a) / ep(b̂ⱼ)**

e compara-se com o **valor crítico** c da t com n − k − 1 graus de liberdade. Se |t| > c, **rejeita-se H0** ao nível escolhido (5% é o padrão). Quase sempre a = 0, e o t é simplesmente b̂ / ep: **quantos erros-padrão o coeficiente está longe de zero**. É o "t" que toda tabela de regressão mostra.

O **valor-p** é a outra forma de dizer o mesmo: a probabilidade de obter um |t| pelo menos tão grande quanto o observado **se H0 fosse verdadeira**. Rejeita-se a 5% quando o valor-p < 0,05.

### Lição 2.1: teste bilateral, passo a passo

Experimento 1 da pasta 01: `apoio_gov = b0 + b1·pos_ec86 + b2·na_base + u` (deputado × ano, 2007-2026). H0: b1 = 0 (com a base constante, o apoio foi o mesmo antes e depois de 2015). H1: b1 ≠ 0 (**bilateral**: não sabemos o sinal de antemão).

| Número | O que quer dizer |
|---|---|
| b̂1 = 0,0122 | Com a base constante, o apoio depois de 2015 é 1,2 p.p. maior |
| σ̂ = √(SQR / gl) = √(391,5 / 10.646) = 0,1918 | O erro típico do modelo, com 10.646 graus de liberdade |
| SQT de pos_ec86 = 2.473,6; R²₁ = 0,0446 | Quanto pos_ec86 varia; e quanto dela é explicado por na_base (pouco) |
| ep(b̂1) = 0,1918 / √(2.473,6 × (1 − 0,0446)) = 0,00394 | A fórmula da variância do cap. 3, agora com σ̂ no lugar de σ |
| t = 0,0122 / 0,00394 = 3,10 | O coeficiente está a 3,1 erros-padrão do zero |
| c = 1,960; valor-p = 0,002 | Valor crítico bilateral de 5% com 10.646 gl; \|t\| > c: **rejeitamos H0** |
| IC95 = [0,0045; 0,0200] | Os valores de b1 que o teste não rejeitaria (seção 3) |

**Leitura.** Rejeitamos que o apoio, com a base constante, tenha sido igual antes e depois de 2015. Mas o número é pequeno (1,2 p.p.), e o teste não diz **por que** mudou: a pasta 01 mostrou que a dummy de período mede a troca de governo, não a regra. **Um teste responde a uma pergunta estatística, não à pergunta causal.**

A fórmula do erro-padrão mostra de onde vem a precisão: σ̂ pequeno (o modelo erra pouco), SQT grande (o x varia muito) e R²ⱼ pequeno (o x não é explicado pelos outros regressores).

> **Correção (15/12/2026): a regra começou em 2014, não em 2015.** A LDO 2014 (Lei 12.919/2013, art. 52) já tornou obrigatória a execução das emendas individuais no exercício de 2014; a EC 86 (março de 2015) só a levou para a Constituição. Com o corte em 2014, o b̂ vira −0,006 (valor-p 0,28); sem a transição 2013-2015, +0,004 (valor-p 0,51). O "aumento" de 1,2 p.p. dependia de contar 2014 como "antes". A lição continua valendo como exercício de teste t, mas o resultado não deve ser usado. Detalhes em [METODOS.md](METODOS.md), seção 1.

### Lição 2.2: teste unilateral

Lição 2.3 da pasta 01. A teoria da troca prevê um sinal: quem recebe mais da cota apoia mais o governo. Então H0: b1 ≤ 0 contra H1: b1 > 0 (**unilateral**).

| Número | O que quer dizer |
|---|---|
| b̂ de frac_paga = 0,1961; ep = 0,0244; t = 8,03 | 10 pontos a mais da cota paga no ano andam junto com 2 p.p. a mais de apoio |
| c unilateral de 5% = 1,645 | Menor que o bilateral (1,96), porque todo o erro de 5% fica de um lado só |
| lider: b̂ = 0,0452; t = 4,34 | Líderes apoiam 4,5 p.p. mais, com os outros fatores constantes; rejeita-se b = 0 |
| pres_comissao: b̂ = 0,0025; t = 0,25; valor-p = 0,806 | **Não** se rejeita b = 0 |

**Leitura.** O t de 8 passa qualquer valor crítico. Uma regra importante: **a alternativa (uni ou bilateral) tem de ser escolhida antes de olhar o sinal**. Escolher a unilateral depois de ver o b̂ dobra, na prática, a chance de erro tipo I.

E o "não rejeitamos" do pres_comissao **não prova que presidir comissão não importa**. Prova só que os dados não distinguem o efeito de zero. A seção 3 mostra quais valores continuam possíveis.

### Lição 2.3: testar contra outro valor (e uma armadilha)

O coeficiente de frac_paga no Bolsonaro foi 0,3663 e no Lula 3, 0,2287 (ep 0,0390). São iguais? Uma primeira ideia é testar H0: b_Lula = 0,3663:

  t = (0,2287 − 0,3663) / 0,0390 = **−3,53** → rejeita.

A conta está certa para H0: b = a com **a conhecido**. Mas 0,3663 também é uma estimativa, com erro-padrão próprio. Tratá-lo como número fixo ignora metade da incerteza. O teste certo é o da **diferença** (seção 4.4 do livro; Lição 4.2 aqui), e lá a conclusão se inverte.

### Lição 2.4: significância estatística × significância econômica

Dois casos extremos:

| Caso | Número | O que quer dizer |
|---|---|---|
| (a) Deputado × votação, 1,1 milhão de linhas (Lição 6.3 da pasta 01): R$ 1 milhão pago **depois** do voto | b̂ = −0,00074; ep = 0,00014; **t = −5,20** | "Estatisticamente significativo", mas o tamanho é −0,07 p.p. por R$ 1 milhão: nada, politicamente. E o pagamento depois não pode causar o voto: o t grande é um sintoma de que **o erro-padrão está errado** (Experimento 6) |
| (b) Apoio médio por ano × fatia discricionária das emendas, **n = 12** | b̂ = −0,0858; ep = 0,0834; t = −1,03; IC95 = [−0,27; 0,10] | Não significativo. Mas o intervalo vai de um efeito negativo grande a um positivo. "Não significativo" aqui quer dizer **"não sabemos"**, não "não tem efeito" |

**Regra do capítulo:** olhe primeiro o **tamanho** e a **unidade** do coeficiente; depois o t. Com n enorme, quase tudo é "significativo"; com n pequeno, quase nada é.

> **O que o valor-p NÃO é.** Não é a probabilidade de H0 ser verdadeira. Não é a probabilidade de o resultado ser "acaso". Não mede o tamanho do efeito. É só: *se H0 fosse verdadeira, qual seria a chance de um t pelo menos tão extremo quanto este?*

---

## 3. Intervalos de confiança

Script: `codigo/03_intervalos.py`. Livro: seção 4.3.

O **intervalo de confiança** (IC) de 95% para bⱼ é

  **b̂ⱼ ± c · ep(b̂ⱼ)**,

em que c é o valor crítico bilateral de 5% (1,96 com n grande). O IC reúne todos os valores a para os quais o teste bilateral de H0: bⱼ = a **não** rejeitaria. É, quase sempre, a forma mais útil de relatar um resultado.

### Lição 3.1: o IC passo a passo

frac_paga na Lição 2.3: IC95 = 0,1961 ± 1,960 × 0,0244 = **[0,1482; 0,2439]**. Em termos de 10 pontos a mais da cota paga: **de 1,5 a 2,4 p.p. de apoio**.

Como ler: se repetíssemos a amostragem muitas vezes e calculássemos o intervalo em cada amostra, 95% dos intervalos conteriam o b verdadeiro. **Não** é "95% de chance de b estar neste intervalo": b é um número fixo; o intervalo é que varia de amostra para amostra.

### Lição 3.2: o nível de confiança e a largura

| Nível | c | IC | Largura |
|---|---|---|---|
| 90% | 1,645 | [0,1559; 0,2362] | 0,0803 |
| 95% | 1,960 | [0,1482; 0,2439] | 0,0957 |
| 99% | 2,577 | [0,1332; 0,2589] | 0,1258 |

Mais confiança, intervalo mais largo: para errar menos vezes, é preciso dizer menos.

### Lição 3.3: o que "não significativo" quer dizer

pres_comissao: IC95 = [−0,0176; 0,0226], isto é, **de −1,8 a +2,3 p.p.** O teste não rejeitou zero, mas também não rejeitaria +2,3 p.p. A conclusão certa: presidir comissão anda junto com algo entre −1,8 e +2,3 p.p. de apoio, e os dados não distinguem esses valores. *Ausência de evidência não é evidência de ausência.* Se a teoria dissesse que presidir comissão vale +5 p.p., o IC **rejeitaria** a teoria: um "não significativo" estreito também é informação.

### Lição 3.4: ICs por governo

| Relação (pasta 01) | Governo | b̂ | ep | IC95 |
|---|---|---|---|---|
| frac_paga → apoio (Lição 2.5) | Temer | 0,0889 | 0,0367 | [0,017; 0,161] |
| | Bolsonaro | 0,3663 | 0,0611 | [0,246; 0,486] |
| | Lula 3 | 0,2287 | 0,0390 | [0,152; 0,305] |
| apoio → dia_metade, em dias (Lição 5.4) | Temer | −45,1 | 13,0 | [−70,6; −19,6] |
| | Bolsonaro | −22,6 | 8,1 | [−38,5; −6,6] |
| | Lula 3 | −89,5 | 7,7 | [−104,5; −74,4] |

![ICs por governo](resultados/fig3_intervalos.png)

**Leitura.** Os três ICs de frac_paga ficam acima de zero; o do Temer quase encosta no zero e nem toca o do Bolsonaro; os do Bolsonaro e do Lula 3 se sobrepõem. No dia_metade (o dia em que o deputado chega à metade da cota paga no ano; negativo = recebe antes), os três ficam abaixo de zero, e o do Lula 3 fica inteiro abaixo dos outros. **Cuidado:** comparar ICs a olho engana. Dois ICs que se sobrepõem podem vir de coeficientes significativamente diferentes. O teste certo é o da diferença (seção 4).

### Lição 3.5: o IC de um efeito grande

Pedidos de emendas de comissão da saúde em 2025 (Lição 3.4 da pasta 01): o líder pediu **R$ 34,1 milhões** a mais que um deputado comum, IC95 = [27,8; 40,5]. O pedido mediano é de R$ 5 milhões, então o IC inteiro é "grande". Parece um resultado à prova de incerteza. O Experimento 6 mostra que não é bem assim.

---

## 4. Testar uma combinação de parâmetros

Script: `codigo/04_combinacao_linear.py`. Livro: seção 4.4 (o exemplo do livro compara o retorno de faculdades de dois e de quatro anos, base `TWOYEAR`).

Muitas perguntas da pesquisa são sobre **diferenças**: o líder pesa mais que o presidente de comissão? O elo entre fidelidade e pagamento ficou mais forte no Lula 3? O pago antes do voto pesa mais que o pago depois? Para H0: b1 − b2 = 0:

  t = (b̂1 − b̂2) / ep(b̂1 − b̂2), com **ep(b̂1 − b̂2) = √[Var(b̂1) + Var(b̂2) − 2·Cov(b̂1, b̂2)]**.

O problema é a covariância, que a tabela de regressão não mostra. O livro ensina o truque da **reparametrização**: definir θ = b1 − b2, escrever b1 = θ + b2 e reescrever o modelo para que θ apareça como coeficiente de uma variável.

### Lição 4.1: o líder pesa mais que o presidente de comissão?

y = apoiou alguma emenda de comissão (RP-8, 2023-2026), modelo de probabilidade linear (Lição 3.3 da pasta 01).

| Número | O que quer dizer |
|---|---|
| lider: 0,1255 (ep 0,0435; t 2,88) | Ser líder aumenta a probabilidade de apoiar uma RP-8 em 12,6 p.p. |
| pres_comissao: 0,0744 (ep 0,0343; t 2,17) | Presidir comissão aumenta em 7,4 p.p. |
| θ̂ = 0,0511; ep = 0,0542; t = 0,94; valor-p = 0,346 | A **diferença** entre os dois cargos: 5,1 p.p., com IC de −5,5 a +15,7 p.p. |
| Cov(b̂_lider, b̂_pres) = 0,000066 | Pequena: pouca gente é líder e presidente ao mesmo tempo |

O script calcula θ de três formas, que dão o mesmo número: (a) à mão, com a matriz de covariâncias; (b) reparametrizando, `apoiou_rp8 = b0 + θ·lider + b2·(lider + pres_comissao) + ...`, em que o coeficiente de `lider` passa a ser θ; (c) com `m.t_test("lider - pres_comissao = 0")`.

**Leitura.** Cada cargo, sozinho, é "significativo". A diferença entre eles não é. **Dois coeficientes significativos não fazem uma diferença significativa.** Para a hipótese D, os dados dizem que os cargos de comando entram mais na moeda de comissão que o deputado comum; não dizem qual deles entra mais.

### Lição 4.2: os governos são diferentes?

Para comparar Bolsonaro e Lula 3, estima-se os dois governos **juntos**, com uma dummy `lula` multiplicada por cada regressor (a interação é assunto do cap. 7). O coeficiente de `frac_paga` vira a inclinação do Bolsonaro; o de `frac_paga × lula`, a **diferença** Lula 3 − Bolsonaro, com o seu próprio erro-padrão.

| Relação | Bolsonaro | θ = Lula 3 − Bolsonaro | t de θ | valor-p |
|---|---|---|---|---|
| frac_paga → apoio | 0,3663 | −0,1376 (ep 0,0711) | −1,93 | 0,053 |
| apoio → dia_metade (dias) | −22,6 | −66,9 (ep 12,4) | −5,39 | < 0,001 |

**Leitura.**

- **frac_paga → apoio:** não se rejeita, a 5%, que os dois governos tenham a mesma inclinação. Na Lição 2.3, tratando 0,3663 como fixo, o t era −3,53 e a conclusão era a oposta. O erro-padrão da diferença (0,071) é **maior** que o de cada coeficiente, porque soma as duas incertezas.
- **apoio → dia_metade:** aqui os governos são diferentes. Votar 100% com o governo em vez de 0% antecipa a cota em 22,6 dias no Bolsonaro e em **89,5 dias** no Lula 3. O elo entre fidelidade e o **momento** do pagamento é mais forte no Lula 3. Com a cota fixa, o que sobra ao governo é a ordem da fila (hipóteses A e B; ver o DESENHO.md).

### Lição 4.3: o pago antes do voto pesa mais que o pago depois?

Deputado × votação (Lição 6.3 da pasta 01), com dummies de votação e de deputado. Reparametrizando com `pago_soma = pago_antes + pago_depois`:

  seguiu_gov = θ·pago_antes + b_d·pago_soma + na_base + dummies, em que **θ = b_antes − b_depois**.

O "pagamento como moeda" prevê θ > 0: o dinheiro que chega **antes** do voto deveria pesar mais que o que chega depois (que não pode ter causado o voto).

| Amostra | θ̂ (por R$ 1 mi) | ep do cap. 4 | valor-p | ep agrupado (Exp. 6) | valor-p |
|---|---|---|---|---|---|
| Todas as votações (1,13 milhão de linhas) | 0,00052 | 0,00020 | 0,010 | 0,00090 | 0,559 |
| Lula 3, votações-chave (18 mil linhas) | −0,00045 | 0,00102 | 0,659 | 0,00171 | 0,793 |

**Leitura.** θ é minúsculo (0,05 p.p. por R$ 1 milhão) e, no Lula 3 nas votações-chave, tem até o sinal trocado. Com o erro-padrão do cap. 4, o de todas as votações parece significativo; com o erro-padrão adequado (Experimento 6), nenhum é. **Não há sinal de que o pagamento individual antes do voto compre o voto.**

---

## 5. O teste F

Script: `codigo/05_teste_F.py`. Livro: seção 4.5 (o exemplo do livro testa se as estatísticas de desempenho de jogadores de beisebol importam para o salário, base `MLB1`).

Para testar **várias restrições ao mesmo tempo** (q restrições, por exemplo q coeficientes iguais a zero), estima-se o modelo **irrestrito** (com todos os regressores) e o **restrito** (com H0 imposta) e compara-se a soma dos quadrados dos resíduos:

  **F = [(SQR_r − SQR_ir) / q] / [SQR_ir / (n − k − 1)]**

Se y é o mesmo nos dois modelos, dá para usar o R²: F = [(R²_ir − R²_r) / q] / [(1 − R²_ir) / (n − k − 1)]. Sob H0 (e o MLC), F tem distribuição F com (q, n − k − 1) graus de liberdade. Rejeita-se H0 se F for maior que o valor crítico.

### Lição 5.1: os cargos importam? (q = 2)

H0: b_lider = 0 **e** b_pres_comissao = 0, no modelo da Lição 2.3.

| Número | O que quer dizer |
|---|---|
| SQR_ir = 232,562; SQR_r = 233,352 | Tirar os cargos faz o modelo errar um pouco mais |
| R²_ir = 0,2799; R²_r = 0,2775 | O ajuste cai 0,24 ponto |
| F = [(233,352 − 232,562) / 2] / [232,562 / 5.553] = **9,44** | Pela SQR; pelo R² dá o mesmo |
| c de 5% da F(2; 5.553) = 3,00; valor-p < 0,001 | F > c: rejeitamos H0. Os cargos, **juntos**, importam |

**Leitura.** O F é puxado pelo líder (t = 4,34), não pelo presidente de comissão (t = 0,25). **Rejeitar uma H0 conjunta diz que pelo menos um dos coeficientes é diferente de zero, não que todos são.** E repare: o R² mal se move, e mesmo assim o F rejeita. Com milhares de observações, pequenas melhoras de ajuste já são detectáveis.

### Lição 5.2: muitas restrições, e o partido na ordem da fila

As 11 dummies de ano (q = 11): **F = 58,5**, valor-p < 0,001. O apoio médio muda de ano para ano (governos, pautas, bases diferentes). Elas são o "tudo o mais" comum a todos os deputados num ano, e ficam no modelo.

O teste mais interessante: na Lição 5.4 da pasta 01 (quem recebe a cota antes), as **dummies de partido** importam?

| Governo | apoio_gov sem partido | com dummies de partido | q | F dos partidos | valor-p |
|---|---|---|---|---|---|
| Temer | −45,1 (t −3,5) | −61,2 (t −3,3) | 30 | 1,18 | 0,233 |
| Bolsonaro | −22,6 (t −2,8) | **1,6 (t 0,1)** | 24 | 3,43 | < 0,001 |
| Lula 3 | −89,5 (t −11,7) | **−79,2 (t −7,2)** | 19 | 2,67 | < 0,001 |

**Leitura.** H0: o partido não importa para a ordem da fila, dados o apoio, os cargos e o caminho do dinheiro.

- **Temer:** não se rejeita H0, e o apoio individual continua pesando.
- **Bolsonaro:** o partido importa (F rejeita) e, **dentro do partido**, o apoio individual deixa de pesar. A fila era organizada por partido.
- **Lula 3:** o partido importa **e** o apoio individual continua pesando dentro do partido.

Para a hipótese B (com quem o governo negocia), esse par de testes é mais informativo que qualquer t isolado: ele separa a troca **coletiva** (partido) da **individual** (deputado).

### Lição 5.3: o mesmo efeito nos três governos? (q = 2)

frac_paga → apoio, com os três governos juntos e interações com `bolso` e `lula` (Temer é a referência):

| Termo | b̂ | ep | t |
|---|---|---|---|
| frac_paga (Temer) | 0,0889 | 0,0485 | 1,83 |
| Bolsonaro − Temer | 0,2774 | 0,0720 | 3,85 |
| Lula 3 − Temer | 0,1397 | 0,0620 | 2,26 |

H0: as duas diferenças são zero. **F = 7,46**, valor-p < 0,001. Pelo menos um governo é diferente; como a Lição 4.2 mostrou que Bolsonaro e Lula 3 não se distinguem bem entre si, a diferença está no Temer (quando só uma parte da cota era paga no próprio ano).

Este é o **formato do teste da hipótese A**: o efeito mudou depois de uma regra nova? Mas aqui a comparação mistura regra, governo e Congresso. O DESENHO.md discute como separar.

### Lição 5.4: a significância geral da regressão e F = t²

O F que aparece no rodapé de toda regressão testa H0: **todos** os coeficientes (menos o intercepto) são zero. No modelo de quem apoiou emenda de relator (RP-9, 2020-2022): R² = 0,0437, k = 6, n − k − 1 = 1.617, **F = (R²/k) / [(1 − R²)/(n − k − 1)] = 12,32**, valor-p < 0,001. Rejeitar é o mínimo; o R² de 4% mostra que quase tudo o que decide quem apoiou emenda de relator está fora do modelo.

Com **uma** restrição, F = t²: para pres_comissao, t = 0,2459, t² = 0,0605 = F. Os valores-p são iguais (contra a alternativa bilateral).

---

## 6. Além do cap. 4: o erro-padrão serve para os nossos dados?

Script: `codigo/06_erros_padrao_realistas.py`. Livro: prévia das seções 8.2 (erro-padrão robusto à heteroscedasticidade), 12.5 (Newey-West) e dos caps. 13-14 (dados em painel).

Tudo o que fizemos até aqui (t, valor-p, IC, F) parte de um erro-padrão que supõe:

- **RLM.5 (homoscedasticidade):** a variância do erro é a mesma para todas as observações;
- **RLM.2 (amostragem aleatória):** as observações não têm nada em comum umas com as outras.

Nos nossos dados, nenhuma das duas vale:

- o **mesmo deputado** aparece em vários anos e em centenas de votações (os erros dele andam juntos);
- a **mesma votação** junta 500 deputados (um choque daquela votação atinge todos);
- na **série diária**, o pagamento vem em lotes, e alguns dias são gigantes.

A boa notícia: o MQO continua **não viesado** (isso depende de RLM.1 a RLM.4). A má: o **erro-padrão** fica errado, quase sempre pequeno demais, e com ele todos os t, valores-p e ICs. As correções:

| Correção | Contra o quê | Capítulo |
|---|---|---|
| **HC1** (robusto à heteroscedasticidade, "de White") | variância do erro diferente entre observações | 8 |
| **Agrupado** (*clustered*) por deputado, por votação, ou nos dois sentidos | erros correlacionados dentro de um grupo | 13-14 (e Botelho et al., na pasta `artigos/`) |
| **Newey-West** (HAC) | variância diferente **e** autocorrelação numa série de tempo | 12 |

Todas mudam só o erro-padrão; os coeficientes ficam idênticos.

### Lição 6.1: diagnóstico

| Número | O que quer dizer |
|---|---|
| correlação entre o resíduo de um deputado num ano e no ano anterior = **0,70** | Quem vota mais com o governo do que o modelo prevê num ano faz o mesmo no seguinte. Se as observações fossem independentes, seria perto de zero |
| desvio-padrão do resíduo: 0,244 fora da base, 0,138 na base | A variância do erro muda com o grupo: RLM.5 também falha |

O erro-padrão do cap. 4 conta cada deputado-ano como informação nova; na verdade, boa parte é repetida.

### Lição 6.2: painel deputado × ano

| Coeficiente | b̂ | ep cap. 4 | ep HC1 | ep agrupado | t cap. 4 | t agrupado | valor-p agrupado |
|---|---|---|---|---|---|---|---|
| Exp. 1: pos_ec86 | 0,0122 | 0,0039 | 0,0034 | 0,0056 | 3,10 | 2,17 | 0,030 |
| Lição 2.3: frac_paga | 0,1961 | 0,0244 | 0,0250 | 0,0313 | 8,03 | 6,26 | < 0,001 |
| frac_paga, Temer | 0,0889 | 0,0367 | 0,0391 | 0,0486 | 2,43 | 1,83 | 0,068 |
| frac_paga, Bolsonaro | 0,3663 | 0,0611 | 0,0661 | 0,0899 | 5,99 | 4,07 | < 0,001 |
| frac_paga, Lula 3 | 0,2287 | 0,0390 | 0,0398 | 0,0482 | 5,87 | 4,75 | < 0,001 |
| dia_metade, Temer | −45,1 | 13,0 | 14,0 | 14,6 | −3,47 | −3,09 | 0,002 |
| dia_metade, Bolsonaro | −22,6 | 8,1 | 9,3 | 10,3 | −2,78 | −2,19 | 0,028 |
| dia_metade, Lula 3 | −89,5 | 7,7 | 8,1 | 8,1 | −11,66 | −10,99 | < 0,001 |

**Leitura.** O HC1 muda pouco; o agrupado por deputado aumenta o erro-padrão em até 50%. O que sobrevive: frac_paga → apoio em todos os governos menos o Temer; apoio → dia_metade forte no Lula 3 e no Temer, no limite no Bolsonaro. O pos_ec86 perde força (t de 3,1 para 2,2).

### Lição 6.3: o teste F com erro-padrão agrupado

O F também depende da matriz de variância. Refazendo o teste das dummies de partido (Lição 5.2) com a matriz agrupada: no Bolsonaro, F = 2,71 (valor-p < 0,001) e o apoio dentro do partido segue nulo (t agrupado 0,07); no Lula 3, o partido importa e o apoio dentro do partido continua forte (t agrupado −7,0). A conclusão da Lição 5.2 se mantém. Um cuidado: com quase 20 restrições e partidos de 1 ou 2 deputados, o F agrupado fica instável (no Lula 3 ele vai a 18,0). Leia a direção, não o tamanho.

### Lição 6.4: quando a variância muda muito (HC1)

Pedidos de RP-8 da saúde, líder:

| Ano | b̂ (R$ mi) | ep cap. 4 | t | ep HC1 | t | valor-p HC1 |
|---|---|---|---|---|---|---|
| 2025 | 34,1 | 3,2 | 10,6 | **12,9** | 2,6 | 0,008 |
| 2026 | 26,4 | 2,3 | 11,7 | **8,8** | 3,0 | 0,003 |

**Leitura.** O HC1 multiplica o erro-padrão por 4. Quase todos pedem pouco, e uns poucos (os líderes) pedem muito, com valores muito diferentes entre si: a variância do erro é enorme justamente no grupo que interessa. O líder continua pedindo mais, mas o IC de 2025 vai de **R$ 8,8 a 59,5 milhões** (era de 27,8 a 40,5). Com y em reais, muito concentrado, use HC1 sempre.

### Lição 6.5: deputado × votação, agrupar por quem?

1.133.182 linhas, 1.229 deputados, 2.875 votações; `seguiu_gov = b_a·pago_antes + b_d·pago_depois + na_base + dummies de votação e de deputado`.

| Erro-padrão | b antes | ep | t | b depois (placebo) | ep | t | valor-p (depois) |
|---|---|---|---|---|---|---|---|
| cap. 4 | −0,00021 | 0,00015 | −1,45 | −0,00074 | 0,00014 | **−5,20** | < 0,001 |
| por deputado | −0,00021 | 0,00049 | −0,44 | −0,00074 | 0,00043 | −1,70 | 0,089 |
| por votação | −0,00021 | 0,00057 | −0,38 | −0,00074 | 0,00052 | −1,42 | 0,155 |
| **dois sentidos** | −0,00021 | 0,00073 | −0,29 | −0,00074 | 0,00066 | **−1,12** | 0,263 |

**Leitura.** O placebo "significativo" (t = −5,2) era um sintoma do erro-padrão errado, não de um efeito: agrupando nos dois sentidos, t = −1,1. Com 1,1 milhão de linhas, a amostra **efetiva** é muito menor: são umas centenas de deputados e uns milhares de votações, e é a variação **entre** eles que informa. Regra para a dissertação: em deputado × votação, agrupar nos dois sentidos (Cameron, Gelbach e Miller, 2011).

E há uma leitura positiva: o IC de b_antes com o erro-padrão nos dois sentidos vai de −0,0016 a +0,0012 por R$ 1 milhão. Um efeito de compra de voto (positivo) maior que **0,12 p.p. por R$ 1 milhão** é incompatível com os dados. É um **nulo preciso**: não "não sabemos", mas "se existe, é pequeno".

### Lição 6.6: a série diária (HC1 e Newey-West)

Lula 3, 1.383 dias, y = R$ milhões pagos no dia (Lição 6.1 da pasta 01).

| Número | O que quer dizer |
|---|---|
| autocorrelação do resíduo: 0,06 (1 dia), −0,05 (7 dias) | O resíduo de hoje quase não se parece com o de ontem |
| os 14 maiores dias (1%) concentram 41% do pago | O pagamento vem em lotes gigantes |
| variância do resíduo 7,1 vezes maior nas semanas antes de votação-chave | Os lotes caíram justamente nessas semanas: RLM.5 falha onde interessa |

| Erro-padrão | antes_chave (R$ mi/dia) | ep | valor-p | F: antes = depois = 0 | antes − depois |
|---|---|---|---|---|---|
| cap. 4 | 60,3 | 21,9 | 0,006 | p 0,003 | p 0,001 |
| HC1 | 60,3 | 38,4 | 0,116 | p 0,085 | p 0,032 |
| Newey-West, 7 dias | 60,3 | 40,5 | 0,137 | p 0,057 | p 0,027 |
| Newey-West, 14 dias | 60,3 | 41,4 | 0,145 | p 0,057 | p 0,029 |
| Newey-West, 30 dias | 60,3 | 41,6 | 0,148 | p 0,061 | p 0,034 |

**Leitura.** O HC1 já quase dobra o erro-padrão; o Newey-West, que corrige a variância diferente **e** a autocorrelação, acrescenta pouco. Com ele, o "a mais na semana antes da votação-chave" deixa de ser significativo sozinho. O que resiste, no limite, é a **diferença** antes − depois (valor-p perto de 0,03): paga-se mais antes que depois. É um indício fraco. Numa série de tempo, use o Newey-West: ele cobre os dois problemas.

### Lição 6.7: resumo

![Quanto o erro-padrão cresce](resultados/fig4_erros_padrao.png)

Em todos os casos, o erro-padrão adequado é maior que o do cap. 4: de 1,1 vez (dia_metade no Lula 3) a 4,6 vezes (deputado × votação). A regra deste projeto daqui em diante:

| Dado | Erro-padrão |
|---|---|
| Deputado × ano | agrupado por deputado |
| Deputado × votação | agrupado por deputado e por votação |
| Partido × votação ou partido × mês | agrupado por partido (poucos grupos: ver DESENHO.md) |
| y em reais, muito concentrado (pedidos, pagos) | HC1, ou agrupado se houver painel |
| Série diária ou semanal | Newey-West |

---

## 7. Relatar os resultados

Script: `codigo/07_relatar.py`. Livro: seção 4.6.

O livro recomenda: coeficientes com o **erro-padrão entre parênteses** logo abaixo, n e R² em cada coluna, a variável dependente e as unidades no título, o tipo de erro-padrão numa nota. As duas tabelas centrais da pasta 01 estão nesse formato em [`resultados/tabela_principal.md`](resultados/tabela_principal.md). A Tabela 1:

**Tabela 1. MQO de apoio_gov em frac_paga, deputado × ano**

| | (1) 2015-26 | (2) Temer | (3) Bolsonaro | (4) Lula 3 |
|---|---:|---:|---:|---:|
| frac_paga | 0,196 | 0,089 | 0,366 | 0,229 |
| | (0,031) | (0,049) | (0,090) | (0,048) |
| na_base | 0,274 | 0,266 | 0,254 | 0,279 |
| | (0,010) | (0,015) | (0,016) | (0,019) |
| lider | 0,045 | 0,058 | −0,026 | 0,123 |
| | (0,015) | (0,020) | (0,029) | (0,025) |
| pres_comissao | 0,003 | 0,011 | −0,022 | 0,021 |
| | (0,013) | (0,018) | (0,030) | (0,022) |
| dummies de ano | sim | sim | sim | sim |
| n | 5.569 | 1.443 | 1.773 | 1.756 |
| R² | 0,280 | 0,392 | 0,096 | 0,310 |

_Erro-padrão entre parênteses, agrupado por deputado._

Como ler de cabeça: se o coeficiente for mais que o dobro do erro-padrão, rejeita-se b = 0 a 5% (bilateral). Coluna (1): 0,196 / 0,031 ≈ 6,3. O IC de 95% é, aproximadamente, coeficiente ± 2 erros-padrão. Por isso relatamos o erro-padrão e não asteriscos: com ele, o leitor faz qualquer teste e qualquer IC.

### O que sobrevive

O quadro completo está em [`resultados/quadro_achados.md`](resultados/quadro_achados.md). Em resumo:

| Hip. | Achado (pasta 01) | Estimativa (ep) | Valor-p | Erro-padrão | Veredito |
|---|---|---|---|---|---|
| A | Apoio, com a base constante, maior depois de 2015 | 0,012 (0,006) | 0,030 | agrupado | frágil: some com o corte em 2014 (LDO 2014); não é causal |
| A/B | Quem recebe mais da cota no ano vota mais com o governo | 0,196 (0,031) | < 0,001 | agrupado | sobrevive (associação) |
| A | O elo frac_paga → apoio é igual nos 3 governos? (F) | | 0,004 | agrupado | rejeita: o Temer é mais fraco |
| A | Lula 3 − Bolsonaro nesse elo | −0,138 (0,106) | 0,195 | agrupado | não se distinguem |
| B | Lula 3: quem vota com o governo recebe antes (dias) | −89,5 (8,1) | < 0,001 | agrupado | sobrevive, também dentro do partido |
| B | Lula 3 − Bolsonaro nesse elo (dias) | −66,9 (13,4) | < 0,001 | agrupado | sobrevive: mais forte no Lula 3 |
| B | Bolsonaro: o mesmo elo dentro do partido | 1,6 (23,4) | 0,945 | agrupado | some: a fila era por partido |
| D | Líder apoia mais emenda de comissão | 0,126 (0,049) | 0,010 | agrupado | sobrevive |
| D | Líder − presidente de comissão | 0,051 (0,057) | 0,366 | agrupado | não se distinguem |
| C/D | Líder pediu mais RP-8 da saúde em 2025 (R$ mi) | 34,1 (12,9) | 0,008 | HC1 | sobrevive, impreciso |
| A/B | Deputado × votação: pago 30 dias antes → voto | −0,0002 (0,0007) | 0,770 | dois sentidos | nada (nulo preciso) |
| A/B | Placebo: pago 30 dias depois | −0,0007 (0,0007) | 0,263 | dois sentidos | nada, como deve ser |
| A/B | Lula 3: pago a mais por dia na semana antes de votação-chave | 60,3 (41,4) | 0,145 | Newey-West | não sobrevive sozinho |
| A/B | Lula 3: semana antes − semana depois | 90,2 (41,4) | 0,029 | Newey-West | indício fraco |
| C | Apoio anual × fatia discricionária (n = 12) | −0,086 (0,075) | 0,252 | Newey-West | sem informação |

"Sobrevive" quer dizer que o acaso amostral dificilmente produziria o número. **Não quer dizer que a relação é causal**: isso depende de RLM.4 (o erro não ter relação com os x), que nenhum teste verifica. É o assunto do DESENHO.md.

---

## 8. O que aprendemos

**Sobre o método (cap. 4):**

- O b̂ é uma variável aleatória; o erro-padrão estima o seu desvio-padrão (Lição 1.2: a fórmula acerta quando as observações são independentes).
- t = (b̂ − a) / ep; o valor-p é a chance de um t tão extremo se H0 fosse verdadeira. Rejeitar H0 não diz nada sobre causalidade nem sobre tamanho.
- O IC é o conjunto dos valores que o teste não rejeita. "Não significativo" com IC largo = não sabemos; com IC estreito em volta de zero = nulo preciso.
- Diferença de coeficientes: teste a diferença, com a covariância (reparametrização, interações ou `t_test`). Comparar ICs a olho, ou testar contra um número estimado como se fosse fixo, engana.
- O F testa várias restrições ao mesmo tempo; com uma restrição, F = t².
- **O erro-padrão do cap. 4 supõe observações independentes e de variância igual.** Nos nossos dados ele é pequeno demais, às vezes 4 vezes. Corrigido, metade dos achados "significativos" da pasta 01 perde força.

**Sobre a pergunta:**

- **A.** A regra começou em 2014 (LDO 2014), e com esse corte o apoio não muda de forma detectável. Não há sinal de compra de voto individual com o pagamento da cota (nulo preciso no nível deputado × votação). No agregado, há um indício fraco de que o Lula 3 paga mais antes das votações-chave do que depois.
- **B.** O resultado mais robusto da pasta 01 é sobre o **momento** do pagamento: no Lula 3, quem vota com o governo recebe a cota quase 90 dias antes, também dentro do partido, e o elo é significativamente mais forte que no Bolsonaro, em que a fila seguia o partido. O governo mudou **como** usa a única alavanca que sobrou.
- **C.** As séries anuais (n = 12) não têm informação para testar a substituição de moedas: é preciso outro desenho.
- **D.** Líderes entram mais nas emendas de comissão (apoio e pedidos), mas com muita imprecisão em reais, e não se distinguem dos presidentes de comissão.

**Próximo passo:** o [DESENHO.md](DESENHO.md) usa esses resultados para propor um desenho de pesquisa mais forte, e o [METODOS.md](METODOS.md) mostra que portas cada método clássico abre com os nossos dados. Na trilha do livro, o próximo capítulo é o 7 (variáveis binárias e interações), que formaliza as comparações entre governos e o modelo de probabilidade linear.

---

## 9. Exercícios

Tente em Python antes de abrir a resposta. Para carregar as amostras: `import sys; sys.path.insert(0, "codigo"); import comum`, e depois `comum.painel_exp2()`, `comum.painel_dia_metade("Lula 3")` ou `comum.deputado_votacao()`.

**1.** Na Lição 2.2, calcule à mão o t e o IC de 95% de `lider` a partir de b̂ = 0,0452 e ep = 0,0104. Em palavras: o que o IC diz sobre o efeito de ser líder no apoio?

<details><summary>Resposta</summary>

t = 0,0452 / 0,0104 = 4,34. IC95 = 0,0452 ± 1,96 × 0,0104 = [0,0248; 0,0656]. Com os outros fatores constantes, ser líder anda junto com algo entre 2,5 e 6,6 p.p. a mais de apoio ao governo. Zero está fora; um efeito de 10 p.p. também. (Com o erro-padrão agrupado da Tabela 1, ep = 0,015 e o IC fica [0,016; 0,074]: a conclusão é a mesma, com menos precisão.)
</details>

**2.** Teste H0: b_frac_paga = 0,1 na Lição 2.3 (isto é, "10 pontos da cota pagos valem 1 p.p. de apoio"), com o erro-padrão do cap. 4 e com o agrupado por deputado.

<details><summary>Resposta</summary>

Cap. 4: t = (0,1961 − 0,1) / 0,0244 = 3,94 (valor-p < 0,001). Agrupado: t = (0,1961 − 0,1) / 0,0313 = 3,07 (valor-p 0,002). Rejeita-se H0 nos dois casos: a associação é maior que 1 p.p. por 10 pontos da cota. Código: `m = comum.mqo(comum.F_EXP2, d, cov="cluster", grupos=comum.codigos(d.deputado_id)); (m.params.exec_pag - 0.1) / m.bse.exec_pag`.
</details>

**3.** No modelo de dia_metade do Lula 3, teste (a) se o caminho do dinheiro importa: H0: b_frac_ff = b_frac_pix = 0; (b) se os dois caminhos aceleram o pagamento igualmente: H0: b_frac_ff = b_frac_pix.

<details><summary>Resposta</summary>

(a) F = 281 (cap. 4) ou 271 (agrupado), valor-p praticamente zero: o caminho importa muito. Quem recebe tudo pelo fundo a fundo ou pelo Pix chega à metade da cota uns 215 a 221 dias antes de quem recebe tudo pelos outros caminhos (convênio, execução federal direta etc.). (b) θ = b_ff − b_pix = 6,4 dias, ep 14,3, valor-p 0,65: não se distinguem. É por isso que a Lição 5.4 da pasta 01 controla o caminho: ele é uma variável omitida forte (b₂ enorme) e anda junto com o apoio. Código: `m.f_test("frac_ff = 0, frac_pix = 0")` e `m.t_test("frac_ff - frac_pix = 0")`.
</details>

**4.** Repita a Lição 6.5 só para o Lula 3, votações-chave. Quantas votações há? O que isso implica para o erro-padrão agrupado por votação?

<details><summary>Resposta</summary>

São 43 votações e 638 deputados. b_antes = −0,00011, com ep 0,00064 (cap. 4), 0,00074 (deputado), 0,00090 (votação) e 0,00097 (dois sentidos). O agrupado por votação usa só 43 grupos: a matriz de variância é estimada com 43 "observações" de choque. A teoria do erro-padrão agrupado exige muitos grupos; com menos de uns 40-50, ele tende a ficar pequeno demais. A saída é o *wild cluster bootstrap* (Cameron, Gelbach e Miller, 2008), discutido no DESENHO.md.
</details>

**5.** (Sem código.) O quadro da seção 7 tem 15 testes. Se todas as H0 fossem verdadeiras, quantos "significativos a 5%" você esperaria por acaso? Pela correção de Bonferroni (nível 0,05 / 15 = 0,0033), quais achados sobrevivem?

<details><summary>Resposta</summary>

15 × 0,05 = 0,75: menos de um, em média. Mas a chance de pelo menos um falso positivo é 1 − 0,95¹⁵ ≈ 54%, se os testes fossem independentes. Com Bonferroni, sobrevivem só três: frac_paga → apoio (agrupado), apoio → dia_metade no Lula 3 e a diferença Lula 3 − Bolsonaro nesse elo (todos com valor-p < 0,001). O F dos três governos (0,0038) fica no limite; o líder nas emendas de comissão (0,010 e 0,008) e a diferença antes − depois na série diária (0,029) não passam. Lição: definir **antes** quais testes são os principais (o pré-registro) é o que dá valor ao valor-p.
</details>

**6.** (Sem código.) Na Lição 2.4, o placebo deu t = −5,2. Por que a reação certa é desconfiar do erro-padrão, e não concluir que "receber dinheiro depois faz o deputado votar menos com o governo"?

<details><summary>Resposta</summary>

Porque o pagamento depois do voto não pode ter causado o voto. Se a regressão "encontra" um efeito onde não pode haver, ou o modelo tem uma variável omitida que anda com o pagamento futuro (por exemplo, o governo atrasa o pagamento de quem vem votando menos, uma relação na direção voto → pagamento), ou o erro-padrão está pequeno demais. O tamanho (−0,07 p.p. por R$ 1 milhão) é desprezível, e com o erro-padrão nos dois sentidos o t cai para −1,1: era o erro-padrão. Placebos servem justamente para isso: um placebo "significativo" é um alarme sobre o método.
</details>

**7.** (Desafio.) Qual é o menor efeito de pago_antes (por R$ 1 milhão) que o desenho deputado × votação detectaria com 80% de chance, a 5% bilateral? Use a regra de bolso **efeito mínimo detectável ≈ 2,8 × ep**.

<details><summary>Resposta</summary>

Com o erro-padrão nos dois sentidos (0,00073): 2,8 × 0,00073 ≈ 0,0020, ou **0,2 p.p. por R$ 1 milhão**. Nos 30 dias antes de uma votação, o deputado recebe em média R$ 1,6 milhão (mediana de R$ 1,2 milhão entre os que recebem algo). Um efeito de uns 0,3 p.p. no voto, na dose média, seria detectado. O desenho tem poder para efeitos pequenos; não detectar nada é informativo. (O 2,8 vem de 1,96 + 0,84: o valor crítico de 5% bilateral mais o quantil de 80% da normal.)
</details>

---

## 10. Glossário português-inglês

| Português (Cengage) | Inglês | Onde aparece |
|---|---|---|
| distribuição amostral | sampling distribution | 1 |
| modelo linear clássico (MLC) | classical linear model (CLM) | 1 |
| hipótese de normalidade (RLM.6) | normality assumption (MLR.6) | 1.1 |
| erro-padrão | standard error | 1, 2 |
| teste de permutação | permutation test | 1.2 |
| hipótese nula / alternativa | null / alternative hypothesis | 2 |
| alternativa unilateral / bilateral | one-sided / two-sided alternative | 2.1, 2.2 |
| estatística t | t statistic | 2 |
| valor crítico | critical value | 2 |
| nível de significância | significance level | 1.2, 2 |
| erro tipo I / tipo II | Type I / Type II error | 1.2 |
| valor-p | p-value | 2 |
| graus de liberdade (gl) | degrees of freedom (df) | 2.1 |
| significância estatística / econômica (prática) | statistical / economic (practical) significance | 2.4 |
| intervalo de confiança (IC) | confidence interval (CI) | 3 |
| combinação linear de parâmetros | linear combination of parameters | 4 |
| reparametrização | reparameterization | 4.1 |
| restrições de exclusão | exclusion restrictions | 5.1 |
| modelo restrito / irrestrito | restricted / unrestricted model | 5.1 |
| estatística F | F statistic | 5 |
| significância geral da regressão | overall significance of the regression | 5.4 |
| erro-padrão robusto à heteroscedasticidade | heteroskedasticity-robust standard error | 6 |
| erro-padrão agrupado | clustered (cluster-robust) standard error | 6 |
| erro-padrão de Newey-West (HAC) | Newey-West (HAC) standard error | 6.6 |
| poder do teste | power | 9 |
| efeito mínimo detectável | minimum detectable effect (MDE) | 9 |
| testes múltiplos | multiple testing | 9 |

## 11. Mapa: este guia × o livro

| Seção do livro (7ª ed.) | Neste guia | Exemplo do livro (base do pacote `wooldridge`) | O que fizemos diferente |
|---|---|---|---|
| 4.1 Distribuições amostrais dos estimadores de MQO | 1 | — | Testamos RLM.6 nos resíduos e simulamos a distribuição de b̂ por permutação |
| 4.2 O teste t (uni e bilateral, outros valores, valor-p, significância econômica) | 2 | salários (`wage1`), desempenho escolar (`meap93`), notas na faculdade (`gpa1`) | Placebo com n = 1 milhão e regressão com n = 12 para contrastar os dois tipos de significância |
| 4.3 Intervalos de confiança | 3 | — | ICs por governo, num gráfico |
| 4.4 Combinação linear de parâmetros | 4 | faculdades de 2 e 4 anos (`twoyear`) | Diferença entre cargos, entre governos (interações) e entre antes e depois do voto |
| 4.5 O teste F (exclusão, forma R², significância geral, F = t²) | 5 | salários no beisebol (`mlb1`) | Dummies de partido como teste de troca coletiva × individual |
| 4.6 Relato dos resultados | 7 | — | Tabelas com erro-padrão agrupado e o quadro do que sobrevive |
| (8.2, 12.5 e caps. 13-14) | 6 | — | Erros-padrão HC1, agrupados e de Newey-West, antes de chegar a esses capítulos |

A numeração das seções segue a 7ª edição da Cengage; confira os títulos exatos no seu exemplar.
