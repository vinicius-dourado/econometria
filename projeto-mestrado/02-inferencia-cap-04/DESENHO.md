# Desenho de pesquisa revisto (dezembro de 2026)

Este arquivo usa o que aprendemos até aqui para propor um desenho de pesquisa mais forte para o mestrado. Ele parte de três fontes:

- os experimentos exploratórios dos caps. 2 e 3 ([pasta 01](../01-experimentos-caps-02-03/GUIA.md));
- a inferência do cap. 4 ([GUIA.md](GUIA.md) desta pasta), que separou o que sobrevive ao acaso do que não sobrevive;
- os desenhos do `chamberofdeputiesBrazil` (`docs/desenhos-de-pesquisa-fronteiras.md`, sobretudo 4-c.1, 6-c.1 e 6-c.2).

Não é um pré-registro. É uma proposta para discutir com a orientação. O [METODOS.md](METODOS.md) complementa este arquivo: corrige a data da regra (2014, pela LDO, e não 2015) e passa método por método, e comparação por comparação entre governos, mostrando que portas os dados abrem ou fecham. Os números de viabilidade citados saem de `codigo/08_viabilidade_desenho.py`; os resultados, do quadro [`resultados/quadro_achados.md`](resultados/quadro_achados.md).

---

## 1. O que os dados já mostraram

| # | Fato | Evidência | O que muda no desenho |
|---|---|---|---|
| 0 | A regra começou em **2014**, não em 2015 | A LDO 2014 (Lei 12.919/2013, art. 52) já obrigava a executar as emendas individuais em 2014; a EC 86 (mar./2015) só a constitucionalizou; a PEC tramitou em 2013 (antecipação). Com o corte em 2014, o "aumento" do apoio do Experimento 1 some (METODOS.md, seção 1) | O único "antes" é até 2013, e o gold não tem nenhuma emenda desse período. O único teste da regra dentro do mesmo governo e legislatura é Dilma 1, 2011-2013 × 2014 |
| 1 | O governo perdeu o **se** e o **quanto** das emendas individuais | Cota RP-6 idêntica entre deputados desde 2019; mais de 95% empenhada desde 2018; mais de 80% paga no próprio ano desde 2023; a desigualdade da fração paga entre deputados caiu (pasta 01, Lições 3.1 e 5.1) | Medir a troca pelo **valor** pago no ano é olhar para a alavanca que já não existe. A fração paga varia cada vez menos |
| 2 | O **quando** continua com o governo, e é usado | No Lula 3, votar 100% com o governo em vez de 0% antecipa a cota em 89 dias (ep agrupado 8), também dentro do partido; a diferença para o Bolsonaro (−67 dias, ep 13) é significativa; no Bolsonaro, a fila seguia o partido (GUIA, 4.2, 5.2 e 6.3) | O momento do pagamento vira a variável central. É o resultado mais robusto até aqui |
| 3 | Não há compra de voto **individual** no curto prazo | Deputado × votação: o pago nos 30 dias antes não muda o voto; com erro-padrão nos dois sentidos, efeitos positivos maiores que 0,12 p.p. por R$ 1 milhão estão descartados (GUIA, 6.5) | O desenho deputado × votação deixa de ser o principal. Vira teste de robustez e de poder (o nulo é preciso) |
| 4 | Há um indício fraco de troca **coletiva** | Lula 3 paga mais na semana antes das votações-chave do que na semana depois (diferença com valor-p ≈ 0,03, Newey-West), para aliados e oposição na mesma proporção (GUIA, 6.6; pasta 01, Lição 6.2) | Se a troca existe, ela é com a Casa, os líderes ou as bancadas, não com cada deputado. A unidade tem de subir para partido × votação ou Casa × semana |
| 5 | O calendário manda no pagamento | Em ano de eleição, a cota é paga antes de julho (vedação da Lei 9.504/1997, art. 73, VI, a); dezembro concentra pagamentos | Dummies de mês ou de semana são obrigatórias. Choques que caem perto da eleição ou de dezembro se confundem com o calendário |
| 6 | A suspensão do STF de 2024 **não é** um evento limpo para o pagamento | Os pagamentos já tinham parado em 6/7/2024 pela vedação eleitoral. A suspensão (14/8 a 2/12) só é a única razão para não pagar entre 27/10 e 1/12: 5 semanas, logo antes do pico de dezembro (`08`, seção 8.1). Em novembro de 2024 o Congresso também negociava a LC 210/2024 | O 4-c.1 perde o seu choque principal. A suspensão pode servir como evento secundário, com janela curta e ressalvas |
| 7 | Desde 2025, a fila do Pix tem duas metades medidas | O plano de trabalho passou a ser aprovado antes do pagamento em 100% das partes pagas; mediana de 21 dias (2025) e 39 dias (2026) da aprovação ao pagamento (`08`, seção 8.2) | O tempo da aprovação ao pagamento é só do governo federal: é a medida mais limpa do "quando" como moeda, sem a capacidade da prefeitura |
| 8 | A maioria dos municípios recebe de vários autores no mesmo ano | Desde 2022, mais de 3/4 das partes do Pix e mais de 90% das partes da saúde fundo a fundo estão em município × ano com 2 ou mais autores (`08`, seção 8.3) | Dá para comparar autores diferentes **no mesmo município e ano**: a capacidade da prefeitura (a variável omitida mais séria do Experimento 5) sai da conta |
| 9 | Líderes entram mais na moeda de comissão, com muita imprecisão | Apoio a RP-8: +12,6 p.p. (ep agrupado 4,9); pedidos de RP-8 da saúde em 2025: +R$ 34 mi, IC95 de R$ 9 a 59 mi (HC1). Líder e presidente de comissão não se distinguem (GUIA, 4.1 e 6.4) | A hipótese D precisa de uma medida melhor (pedidos de RP-8 de todos os ministérios, não só da saúde) e de variação no cargo (trocas de líder) |
| 10 | Séries anuais não testam nada | Apoio médio × fatia discricionária: n = 12, IC de −0,27 a +0,10 (GUIA, 2.4) | A hipótese C precisa de painel (partido × mês) e de eventos, não de série anual |

---

## 2. A pergunta, reformulada

A pergunta geral continua: **a impositividade e a cota fixa das emendas afetaram a gestão de coalizão?** O que os dados mostram permite dizer **como** ela pode ter afetado, e isso muda o que testar.

> A impositividade tirou do Executivo o **se** e o **quanto** das emendas individuais, mas não o **quando**. A gestão de coalizão perdeu capacidade (hipótese A), ou se adaptou, passando a usar o momento do pagamento (B), as moedas não impositivas (C) e a negociação coletiva com líderes (D)?

Essa formulação liga o projeto ao debate clássico sobre emendas e apoio no Brasil: de um lado, a execução das emendas como moeda de troca individual (Pereira e Mueller, 2002); de outro, a centralização via partidos, líderes e agenda (Figueiredo e Limongi, 2002). Os nossos achados até aqui sugerem que, **depois** da impositividade, sobra pouco espaço para a troca individual pelo valor, e a troca que sobrevive passa pelo tempo e pelos líderes. É uma hipótese nova o bastante para ser a contribuição da dissertação.

As quatro hipóteses, com um resultado mensurável cada:

| | Hipótese | Pergunta operacional | Resultado principal (definido antes de olhar) |
|---|---|---|---|
| A | Governo mais fraco | O apoio nas votações de interesse do governo caiu quando a regra tirou discricionariedade, para os deputados mais expostos à regra? | Seguir o governo nas votações em que o partido orientou diferente (P1 `divergente`, `seguiu_gov`) |
| B | Com quem negocia | O governo usa a ordem da fila para premiar a fidelidade? Do deputado ou do partido? | Dias da aprovação do plano de trabalho ao pagamento (Pix, 2025-2026) |
| C | Outras moedas | Quando uma moeda muda (pasta, RP-9, RP-8), as outras compensam? | Posição na fila e participação no RP-8 da bancada, por partido e mês |
| D | Líderes | A troca passa pelos líderes? | Pagamento às emendas do líder e da bancada antes das votações, e orientação do partido seguindo o governo |

---

## 3. Desenhos propostos

### Desenho 1 (principal): a fila do pagamento como moeda (B, D)

**Pergunta.** Com o valor fixo, o governo usa a ordem da fila do pagamento para premiar quem vota com ele? Premia o deputado ou o partido?

**Unidade.** Parte de emenda (o plano de ação do Pix; a nota de empenho da saúde fundo a fundo), do `fato_parte` do gold, ligada ao autor.

**Resultado.** Para o Pix de 2025-2026: dias entre a aprovação do plano de trabalho (`dt_pt_aprovacao`) e o primeiro pagamento (`dt_primeiro_pagamento`). Essa é a metade da fila que depende só do governo federal (fato 7). Para a saúde (2016 em diante, série longa): dias entre o empenho e o depósito do FNS (`dt_deposito`); a data de início exata tem de ser escolhida no dicionário do gold. Alternativa binária: "pago em até 30 dias depois de liberado" (modelo de probabilidade linear, cap. 7).

**Tratamento.** Fidelidade do autor **antes** de a parte ficar pronta para pagar: a taxa de apoio nas votações orientadas dos 90 dias anteriores à aprovação do plano. Medida antes, ela não pode ter sido causada pelo pagamento (o problema de direção da pasta 01).

**Comparação.** Efeitos fixos de **município × ano** (fato 8: mesma prefeitura, mesmo ano, autores diferentes) e de **área** (mesmo ministério). Numa segunda especificação, efeitos fixos de **partido × ano**: se a fidelidade individual continua importando dentro do partido, a troca é individual; se some, é partidária (a Lição 5.2 do GUIA já mostra essa diferença entre Bolsonaro e Lula 3).

```
dias_pt_pag(p) = b1·apoio_previo(autor) + b2·lider(autor) + FE(município × ano) + FE(área) [+ FE(partido × ano)] + u
```

**Grupo de comparação extra.** As partes de **senadores** estão na mesma fila e no mesmo município, mas os senadores não votam na Câmara. Se as partes de deputados fiéis andam mais rápido que as de senadores do mesmo município nas semanas antes de votações-chave da Câmara, e as de deputados não fiéis não, o padrão vem da negociação na Câmara.

**Placebos.** Apoio medido **depois** do pagamento (não pode ter causado a ordem); partes da saúde fundo a fundo, cujo rito depende menos de escolha política (se o padrão aparece igual lá, desconfie).

**Ameaças.** (a) A capacidade de análise do ministério muda no ano: efeitos fixos de área × mês. (b) A própria aprovação do plano pode ser política (o ministério aprova antes o plano do aliado): medir também a primeira metade da fila, com a data de envio do plano, para ver onde está a discricionariedade. (c) Seleção: só entram partes aprovadas; comparar a taxa de aprovação por fidelidade do autor.

**Inferência.** Erro-padrão agrupado por autor e por município (dois sentidos); milhares de grupos nas duas dimensões.

**Capítulos.** 7 (dummies, probabilidade linear), 13-14 (efeitos fixos de alta dimensão), 8 (erro-padrão robusto). Robustez fora do Wooldridge básico: modelo de duração (Cox).

### Desenho 2: a troca coletiva antes das votações (A, B, D)

Reformula o 6-c.1 no nível em que a troca parece acontecer (fatos 3 e 4).

**(a) Casa × semana.** y = pago na semana (total, Pix, saúde); x = haver votação de interesse do governo na semana seguinte. O problema da Lição 6.1 da pasta 01 é que o governo escolhe quando votar: pode pautar depois de pagar. Uma saída é usar o **prazo das medidas provisórias**: a MP perde a eficácia em 120 dias e tranca a pauta depois de 45 (CF, art. 62, §§ 3º, 6º e 7º), e essas datas são fixadas no dia da edição, antes de qualquer pagamento. As semanas antes do vencimento de MPs importantes são "votações-chave" com data predeterminada. Erro-padrão de Newey-West.

**(b) Partido × votação.** y = o partido orientou como o governo (P1 `orientacao_partido`) e a coesão da bancada; x = fração da cota da bancada paga nas 2 semanas antes. Efeitos fixos de partido e de votação; placebo com as 2 semanas depois.

**(c) Líderes.** x = pagamento às emendas do próprio líder antes da votação; y = voto da bancada que ele conduz. Testa a história do exercício 8 da pasta 01: o governo compra o líder, e o líder entrega a bancada.

**Votações de interesse do governo, definidas antes.** A margem do placar (usada até aqui) é endógena: o pagamento pode mudar a margem. Trocar por uma lista ex ante: MPV, PEC, PLN e PLP (P1 `sigla_prop`), proposições do Executivo (`dados/executivo/` do chamberofdeputiesBrazil) e urgências pedidas pelo governo.

**Inferência.** Partidos são 26 a 35 por governo, e votações-chave, de 36 a 56 (`08`, seção 8.4): poucos grupos. Usar o **wild cluster bootstrap** (Cameron, Gelbach e Miller, 2008) e relatar o número de grupos.

### Desenho 3: as moedas se substituem? (C)

**Eventos dentro do mesmo governo** (o 6-c.2 do chamberofdeputiesBrazil): a entrada de PP e Republicanos no ministério (set./2023) e a saída anunciada de União Brasil e PP (set./2025). Unidade: partido × mês. Resultados: posição média da bancada na fila do pagamento (Desenho 1), participação no RP-8, apoio nas votações divergentes. Se pasta e "quando" são substitutos, o partido que ganha ministério deveria perder prioridade na fila (o governo já pagou com a pasta); se são complementos, ganhar.

**Inferência.** Com 2 partidos tratados, o erro-padrão agrupado não funciona. Usar **inferência por permutação** (sortear quais partidos seriam os tratados e ver onde fica o efeito observado) ou o método de Conley e Taber (2011) para poucos tratados. Capítulo 13 (diferenças em diferenças).

### Desenho 4: o governo ficou mais fraco? (A)

É a hipótese mais difícil. A regra começou em 2014 (LDO 2014), e comparar antes e depois mistura a regra com a eleição de 2014, a crise do governo Dilma e o impeachment (pasta 01, Lição 1.4); com o corte certo, o "aumento" de 1,2 p.p. some (METODOS.md, seção 1). Duas rotas:

- **Dose contínua em 2014.** Medir, em 2008-2013, quanto a execução das emendas de cada deputado dependia de favor do governo (o desvio da sua taxa de execução em relação à média do ano) e comparar a mudança no apoio dos mais e dos menos "dependentes" entre 2011-2013 e 2014, dentro do governo Dilma 1 e da 54ª legislatura (diferenças em diferenças com dose, cap. 13). Usar o ciclo anterior (2007-2010) como placebo. Precisa das emendas de 2008-2013 (SIGA), que o gold ainda não tem. Sem a dose, a comparação de ciclos tem um único ano tratado e não admite inferência (METODOS.md, seção 2).
- **Reenquadrar A como descrição.** Se não houver variação limpa, a dissertação pode tratar A como um fato descritivo bem medido (o apoio nas votações divergentes não caiu de forma detectável) e concentrar a identificação em B, C e D, que dizem **como** o governo compensou.

---

## 4. Plano de inferência

O cap. 4 e o Experimento 6 deixaram quatro regras:

1. **O erro-padrão segue a estrutura dos dados.**

   | Desenho | Unidade | Erro-padrão | Grupos |
   |---|---|---|---|
   | 1 | parte × autor | agrupado por autor e por município | milhares × milhares |
   | 2a | Casa × semana | Newey-West | ~50 semanas por ano |
   | 2b, 2c | partido × votação | wild cluster bootstrap por partido; agrupado por votação | 26 a 35 partidos |
   | 3 | partido × mês | permutação entre partidos | 2 tratados |
   | robustez | deputado × votação | agrupado nos dois sentidos | ~600 deputados × centenas de votações |

2. **Relatar intervalos e o efeito mínimo detectável**, não só valores-p. Um nulo com IC estreito (como o do deputado × votação: efeito mínimo detectável de 0,2 p.p. por R$ 1 milhão) é um resultado.

3. **Testes múltiplos.** O quadro do GUIA tem 15 testes; com Bonferroni, só 3 sobrevivem. Definir **um teste principal por hipótese** (4 no total), corrigir só entre eles (Holm) e chamar o resto de exploratório.

4. **Pré-registro.** Os desenhos 1 e 2 têm muitas escolhas (janela de apoio, definição de votação-chave, início da fila). Registrar hipóteses, variáveis, especificações e testes principais **antes** de rodar a versão final. Como 2025-2026 já foram olhados em parte, a confirmação limpa seria em 2027 (outro Congresso, talvez outro governo: o que também testa se o padrão é do governo ou da regra).

---

## 5. Ameaças e respostas

| Ameaça | Onde morde | Resposta |
|---|---|---|
| Direção (o voto causa o pagamento ou o pagamento causa o voto?) | Todos | Ordem no tempo: apoio medido antes; placebo com o pagamento depois |
| Capacidade da prefeitura | Desenho 1, Experimento 5 | Efeitos fixos de município × ano; medir só a metade federal da fila |
| Calendário (eleição, dezembro, LOA tardia) | Desenhos 1 e 2 | Efeitos fixos de semana ou de mês; nunca comparar através de julho em ano de eleição |
| Agenda endógena (o governo pauta depois de pagar) | Desenho 2 | Votações de interesse definidas ex ante; prazo das MPs como data predeterminada |
| Troca de governo junto com a regra | Desenho 4, fim do RP-9 | Só usar choques dentro do mesmo governo; dose contínua |
| Poucos grupos | Desenhos 2b, 3 | Wild cluster bootstrap; permutação |
| Testes demais | Todos | Pré-registro; um teste principal por hipótese |
| Erro de medida (apoiadores do RP-9 incompletos; pedidos só da saúde) | C, D | Tratar como "apoiou ou não"; buscar pedidos dos outros ministérios (cap. 9) |

---

## 6. Dados a construir

| Dado | Para quê | Onde |
|---|---|---|
| Data de envio, análise e aprovação do plano de trabalho | Separar prefeitura, ministério e Tesouro na fila (Desenho 1) | TransfereGov (já corrigido no pipeline; tabelas de análise do plano no silver `tg_*`) |
| Lista ex ante de votações de interesse do governo e vencimentos de MP | Desenho 2 | P1 (`sigla_prop`), `dados/executivo/` |
| Data de pagamento de RP-8 e RP-9 | Estender o "quando" às moedas discricionárias (C) | Ligar as notas de empenho do SIGA às ordens bancárias do Portal, como o gold já faz para as individuais |
| Pedidos de RP-8 dos outros ministérios | Hipótese D em reais | Equivalentes ao painel do FNS em outros ministérios |
| Emendas de 2008-2013 | Hipótese A (antes da LDO 2014) | SIGA Brasil |
| Ordens bancárias de 2015 (restos a pagar de 2014 e antes) | Pagamento no Dilma 2 (comparação Dilma 2 × Temer) | Portal da Transparência |
| Voto do impeachment (17/4/2016) e 2ª denúncia contra Temer (25/10/2017) no P1 | Grupos pré-determinados; estudos de evento | chamberofdeputiesBrazil |
| Votos de prefeito por candidato (2016, 2020, 2024) | Regressão descontínua em eleições municipais apertadas (B) | TSE |
| Datas de troca de líder | Hipótese D com variação no cargo | `lideres` do chamberofdeputiesBrazil |
| Pontos ideais e pivotalidade | Quem o governo precisa comprar | Estimados com as votações (o 6-c.1 já prevê) |
| RP-2 dos ministérios por partido e mês | Hipótese C | `despesa_rp_mes` previsto no chamberofdeputiesBrazil |

---

## 7. Matriz: hipótese × desenho × dados × capítulo

| Hipótese | Desenho | Dados principais | Já disponível? | Capítulos do Wooldridge |
|---|---|---|---|---|
| A | 4 (dose contínua em 2014); robustez com deputado × votação | P1; emendas 2008-2013 | Em parte (falta 2008-2013) | 7, 13 |
| B | 1 (fila); 2a (Casa × semana) | `fato_parte` com datas; P1; prazos de MP | Sim, falta a lista ex ante | 7, 8, 12, 13-14 |
| C | 3 (eventos de gabinete) | Gabinetes; RP-8; fila | Sim | 13 |
| D | 1 (líder na fila); 2c (líder antes da votação) | Líderes; pedidos de RP-8; P1 | Em parte (pedidos só da saúde) | 7, 9, 13-14 |

---

## 8. Próximos passos

1. **Construir a variável da fila** (dias da aprovação do plano ao pagamento, por parte) e rodar a versão descritiva do Desenho 1, com efeitos fixos de município × ano. É o teste mais barato e o que mais informa (os dados já estão no gold).
2. **Montar a lista ex ante** de votações de interesse do governo e dos vencimentos de MP.
3. **Escrever o pré-registro** dos desenhos 1 e 2: hipóteses, variáveis, erros-padrão e os quatro testes principais.
4. **Seguir a trilha:** o cap. 7 (variáveis binárias e interações) formaliza as comparações entre governos e o modelo de probabilidade linear usados aqui; os caps. 13-14 trazem os efeitos fixos e as diferenças em diferenças dos desenhos 1 e 3.
5. **Levar à orientação** a reformulação da seção 2 e a decisão sobre a hipótese A (identificação causal ou descrição).

## Referências citadas

- Cameron, A. C.; Gelbach, J. B.; Miller, D. L. (2008). Bootstrap-based improvements for inference with clustered errors. *Review of Economics and Statistics*.
- Cameron, A. C.; Gelbach, J. B.; Miller, D. L. (2011). Robust inference with multiway clustering. *Journal of Business & Economic Statistics*.
- Conley, T. G.; Taber, C. R. (2011). Inference with "difference in differences" with a small number of policy changes. *Review of Economics and Statistics*.
- Figueiredo, A. C.; Limongi, F. (2002). Incentivos eleitorais, partidos e política orçamentária. *Dados*, v. 45, n. 2.
- Pereira, C.; Mueller, B. (2002). Comportamento estratégico em presidencialismo de coalizão: as relações entre Executivo e Legislativo na elaboração do orçamento brasileiro. *Dados*, v. 45, n. 2.
- Wooldridge, J. M. *Introdução à Econometria: uma abordagem moderna*, 7ª ed. Cengage.
