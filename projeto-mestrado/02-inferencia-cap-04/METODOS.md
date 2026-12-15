# Métodos clássicos × os nossos dados: que portas se abrem e quais se fecham

Este arquivo responde a duas observações feitas depois da primeira versão do [DESENHO.md](DESENHO.md):

1. **A impositividade não começou em 2015.** A pasta 01 tratou 2015 (EC 86) como o primeiro ano da regra. Mas a execução obrigatória das emendas individuais já valia em 2014, por força da LDO. A comparação "antes × depois de 2015" não é limpa.
2. **Para cada método econométrico clássico, como os nossos dados e o contexto abrem ou fecham desenhos de pesquisa?** Faz sentido comparar Dilma 2 com Temer? Que outras comparações reduzem o risco de viés de seleção, de heterogeneidade e de confusão com o calendário?

Os números citados saem de `codigo/09_portas_dos_desenhos.py` (seção 9 da [saída completa](resultados/saida_completa.txt)) e de `codigo/08_viabilidade_desenho.py`.

---

## 1. A linha do tempo da regra, corrigida

| Quando | O quê | Consequência para os dados |
|---|---|---|
| até 2013 | Execução das emendas individuais é discricionária: o governo escolhe se, quanto e quando paga | O único "antes" verdadeiro |
| 2013 | A PEC do orçamento impositivo tramita na Câmara (aprovada na CCJ em abril de 2013) | **Antecipação**: deputados e governo já sabiam que a regra vinha |
| 24/12/2013 | **LDO 2014** (Lei 12.919/2013, art. 52): execução obrigatória das emendas individuais até 1,2% da receita corrente líquida, metade em saúde, no exercício de 2014 | **2014 é o primeiro ano impositivo**, por lei ordinária (podia mudar a cada LDO) |
| 2/1/2015 | LDO 2015 (Lei 13.080/2015, arts. 54-65) regulamenta a regra para 2015 | — |
| 17/3/2015 | **EC 86/2015**: a regra vai para a Constituição (art. 166, §§ 9º a 18) | A regra deixa de depender da LDO de cada ano |
| 2020 | EC 100/2019 (bancada impositiva) e EC 105/2019 (transferência especial, o "Pix") passam a valer; começa o RP-9 | Várias mudanças no mesmo ano, mais a pandemia |
| dez./2022 | STF derruba o RP-9; EC 126/2022 sobe a cota para 2% da RCL | Junto com a troca de governo e de legislatura |
| 2024-2025 | ADPF 854 e LC 210/2024: plano de trabalho aprovado antes do pagamento, rastreabilidade | Dentro do mesmo governo e da mesma legislatura |

Fontes: [Lei 12.919/2013 (LDO 2014)](https://planalto.gov.br/ccivil_03/_ato2011-2014/2013/Lei/L12919.htm); [Congresso em Foco, sanção da LDO 2014](https://congressoemfoco.com.br/noticia/54572/dilma-sanciona-ldo-com-principios-do-orcamento-impositivo); [Senado, Orçamento em Discussão nº 16/2015, sobre a EC 86 e a LDO 2015](https://www12.senado.leg.br/orcamento/documentos/estudos/tipos-de-estudos/orcamento-em-discussao/edicao-16-2015-o-orcamento-impositivo-das-emendas-individuais-disposicoes-da-emenda-constitucional-no-86-de-2015-e-da-ldo-2015); [EC 86/2015](https://planalto.gov.br/ccivil_03/constituicao/Emendas/Emc/emc86.htm); [CCJ da Câmara aprova a PEC (abril de 2013)](https://www.em.com.br/app/noticia/politica/2013/04/03/interna_politica,366754/ccj-da-camara-aprova-proposta-do-orcamento-impositivo.shtml).

**O que muda nos nossos resultados.** O Experimento 1 (pasta 01) comparava 2007-2014 com 2015-2026 e achava +1,2 p.p. de apoio "depois da regra". Refazendo (exp. 9.1, erro-padrão agrupado por deputado):

| Corte | b̂ | ep | valor-p |
|---|---|---|---|
| 2015 (como na pasta 01) | +0,0122 | 0,0056 | 0,030 |
| 2014 (LDO 2014) | −0,0062 | 0,0057 | 0,275 |
| 2015, sem a transição 2013-2015 | +0,0042 | 0,0064 | 0,514 |

O sinal se inverte com o corte certo, e sem a transição o efeito some. O "aumento" dependia de contar 2014, um ano de queda do apoio a Dilma, como "antes". Esse resultado não deve ser usado. (O GUIA e o quadro do que sobrevive foram corrigidos.)

**E os dados de emendas?** O gold começa em 2015 (SIGA) e tem as partes de 2014 sem valor pago. Ou seja: **não temos nenhuma emenda do período discricionário**. Qualquer desenho que precise do comportamento do governo antes da regra (quem ele favorecia, quanto atrasava) depende de baixar o SIGA de 2008 a 2013.

---

## 2. Comparações entre governos: quais fazem sentido, e como

A regra de ouro do `chamberofdeputiesBrazil` vale aqui: um choque só é útil se acontece **dentro do mesmo governo e da mesma legislatura**, ou se o desenho separa o choque das trocas de governo e de Congresso.

| Comparação | O que fica constante | O que muda | Serve para | Riscos |
|---|---|---|---|---|
| **Dilma 1: 2011-2013 × 2014** | governo, legislatura, deputados | a regra (LDO 2014) | o único teste da regra dentro do mesmo governo | 2014 é ano eleitoral; junho de 2013; crise; 16% dos deputados-ano com menos de 20 votações em 2014 (estavam em campanha) |
| **Ciclos: (2014 − 2011-13) − (2010 − 2007-09)** | posição no ciclo eleitoral | a regra, o governo | descontar o "efeito ano eleitoral" | um só ano tratado: a inferência não funciona (ver abaixo) |
| **Dilma 2 × Temer** (2015-mai./2016 × mai./2016-2018) | legislatura (55ª), regra (constitucional), 515 deputados presentes nos dois | o governo e a coalizão | medir quanto muda a relação emendas × apoio **quando só o governo muda** | o impeachment é endógeno; a pauta muda; quase não há pagamento datado no Dilma 2 |
| **Bolsonaro 2019 × 2020-2022** | governo, legislatura | a estratégia (centrão entra, RP-9 nasce), EC 100 e EC 105, pandemia | entrada de uma moeda nova (RP-9) | muitas mudanças no mesmo ano |
| **Bolsonaro × Lula 3** (2022 × 2023) | quase nada | governo, legislatura, fim do RP-9, EC 126 | só com desenhos que diferenciam tudo isso (parte × município) | é a pior comparação direta |
| **Lula 3: 2023-2024 × 2025-2026** | governo, legislatura | LC 210 e ADPF 854; presidência da Câmara (fev./2025) | regras de rastreabilidade; a fila do Pix | troca de presidente da Câmara no mesmo momento |

### Dilma 2 × Temer, em detalhe

**Faz sentido, mas não para testar a regra.** A regra é a mesma nos dois períodos (EC 86). O que a comparação isola é o **efeito do governo**: os mesmos 515 deputados, no mesmo Congresso, sob a mesma regra de emendas, com outro presidente e outra coalizão. Isso tem dois usos:

1. **Como "calibração" do efeito de trocar o governo.** Se a relação entre receber a cota e apoiar muda muito entre Dilma 2 e Temer (sem mudança de regra), uma mudança parecida entre Bolsonaro e Lula 3 não pode ser atribuída ao fim do RP-9. O Dilma 2 × Temer dá a ordem de grandeza da parte "governo".
2. **Como diferença em diferenças por lado.** O exp. 9.3 mostra a virada: nos deputados de fora da esquerda, o apoio vai de 64% (Dilma 2) a 92% (Temer); nos da esquerda, de 79% a 61%. Com um grupo definido **antes** da troca (o partido em 2015, ou o voto declarado no impeachment), dá para comparar como cada lado foi tratado na fila do pagamento antes e depois de maio de 2016.

**Como fazer bem feito:**

- **Resultado comparável entre governos.** "Seguir o governo" muda de sentido quando muda a pauta. Usar resultados que não dependem do governo: seguir o **próprio partido** contra o governo (P1 `divergente`), ou a posição na fila do pagamento (que é a mesma régua nos dois).
- **Grupos pré-determinados.** Definir os lados pelo que se sabia antes da troca. O voto do impeachment (17/4/2016) **não está no P1** com orientação do governo: precisa ser acrescentado.
- **Atrito.** Deputados viram ministros, secretários ou candidatos e saem; suplentes entram. O governo usa isso (exonera ministros para votar). Usar só quem está nos dois períodos e mostrar quem saiu, por lado.
- **Dado que falta.** No gold há R$ 136 milhões pagos com data no Dilma 2, contra R$ 14,2 bilhões no Temer. Sem as ordens bancárias de 2015 (restos a pagar de 2014 e antes) no Portal da Transparência, o lado "pagamento" do Dilma 2 fica cego.

### Dilma 1 × Lula 2 por ciclos: um exemplo de porta que parece aberta

O exp. 9.2 compara a mudança do apoio no ano eleitoral de 2014 (primeiro ano impositivo) com a do ano eleitoral de 2010 (sem a regra): **−11,3 p.p.**, com t = −14 agrupando por deputado. Parece um resultado forte. Não é:

- O "tratamento" é um choque comum a todos os deputados num só ano. Há **um** ano tratado. Agrupar por deputado não conta isso; com um ano tratado não há inferência possível pelos métodos usuais (Conley e Taber, 2011).
- Fazendo a mesma conta para as outras posições do ciclo (placebos), o ano 1 dá **+9,9 p.p.**: o apoio oscila quase tanto de um ano para o outro sem mudança de regra. Com 4 posições, o menor valor-p de uma permutação é 1/4.

A porta só abre com **variação entre deputados dentro de 2014**: uma dose (quem dependia mais do favor do governo para ver suas emendas executadas antes de 2014). Com isso, a diferença em diferenças compara deputados mais e menos expostos no mesmo ano, e o choque comum sai. É o desenho mais promissor para a hipótese A, e depende do SIGA de 2008-2013.

---

## 3. Método por método

Para cada método: o que ele supõe, que portas os nossos dados abrem ou fecham, e o uso recomendado.

### 3.1 Antes × depois e séries de tempo interrompidas (caps. 10 a 12)

- **Supõe:** sem a regra, a série teria continuado a tendência anterior.
- **Fecha:** cada mudança de regra coincide com troca de governo, de legislatura ou com o ciclo eleitoral (2014, 2015, 2020, 2023). A série anual do apoio tem 20 pontos; a do pagamento datado começa em 2016, depois da regra.
- **Abre:** séries **diárias ou semanais** dentro de um governo (Lição 6.6 do GUIA, com Newey-West), para eventos de data conhecida.
- **Uso:** descritivo, e para eventos dentro do mesmo governo. Nunca como teste principal da regra.

### 3.2 MQO com controles: seleção nos observáveis (caps. 3 e 7)

- **Supõe:** depois dos controles, quem recebe antes não difere em nada que afete o voto (RLM.4).
- **Fecha:** ideologia, ambição (quem vai disputar prefeitura), capacidade da prefeitura e relação pessoal com o líder não estão nos dados. O Experimento 5 da pasta 01 mostrou como uma omitida (o caminho do dinheiro) mudava o coeficiente.
- **Abre:** controles melhores que já existem: concentração do voto e dependência de redutos (`depfed_resumo`), candidatura a prefeito (`candidatos_municipais`, ligável por `cpf_hash`), cargos.
- **Uso:** como primeiro passo e para relatar como o coeficiente muda com os controles (sensibilidade), não como identificação.

### 3.3 Efeitos fixos (caps. 13 e 14)

- **Supõe:** o que não se observa é constante dentro da unidade (deputado, município, votação).
- **Abre muito:** é o método que melhor combina com os nossos dados. Efeito fixo de **deputado** tira ideologia e habilidade estáveis; de **votação** tira a pauta; de **município × ano** tira a capacidade da prefeitura (mais de 3/4 das partes do Pix e de 90% das da saúde estão em municípios com 2 ou mais autores no ano: exp. 8.3).
- **Fecha:** o que muda no tempo dentro da unidade (a ambição antes de uma eleição municipal, a troca de partido) continua omitido. E o efeito fixo tira a variação entre unidades: com deputado fixo, só sobra o que muda no mesmo deputado.
- **Uso:** base de todos os desenhos principais (DESENHO.md, desenhos 1 e 2).

### 3.4 Diferenças em diferenças (cap. 13)

- **Supõe:** tendências paralelas: sem o tratamento, tratados e controles teriam evoluído igual.
- **Abre:** (a) **dose contínua** em 2014 (com o SIGA 2008-2013); (b) **eventos de gabinete** dentro do mesmo governo (PP e Republicanos em set./2023); (c) **lados definidos antes** da troca Dilma 2 → Temer; (d) **regras diferentes para tipos de emenda do mesmo parlamentar** (a individual impositiva desde 2014; a de bancada só desde 2020; a de comissão nunca): comparar a execução dos tipos dentro do mesmo parlamentar e ano.
- **Fecha:** um único ano ou um único grupo tratado (ciclos, exp. 9.2); tratamentos que chegam em datas diferentes com efeitos diferentes, em que o estimador de dois efeitos fixos (TWFE) mistura comparações erradas (Goodman-Bacon, 2021).
- **Cuidados:** mostrar as tendências antes do evento (estudo de evento); usar estimadores robustos à heterogeneidade (Callaway e Sant'Anna, 2021; de Chaisemartin e D'Haultfœuille, 2020); inferência por permutação com poucos tratados.

### 3.5 Estudo de evento

- **Supõe:** a data do evento não foi escolhida por causa do resultado.
- **Abre:** votações grandes de **data fixada por outros** (a Mesa, o prazo constitucional): a 1ª denúncia contra Temer (2/8/2017), a reforma da Previdência (10/7/2019) e a reforma tributária (6/7/2023) estão no P1 com orientação do governo (a 2ª denúncia, de 25/10/2017, não está e precisa ser conferida); os **vencimentos de medidas provisórias** (120 dias) são datas predeterminadas. Pagamento por deputado e por dia (P2) nas semanas antes e depois.
- **Fecha (por enquanto):** o impeachment (17/4/2016) não está no P1 com orientação, e o Dilma 2 quase não tem pagamento datado. Votações cuja data o governo escolhe (pautar depois de pagar) não servem como evento.

### 3.6 Regressão descontínua (fora do livro básico)

- **Supõe:** perto do corte, quem fica de um lado é comparável a quem fica do outro.
- **Abre:** **eleições municipais apertadas** (2016, 2020, 2024): municípios em que o prefeito do partido aliado ganhou por pouco × perdeu por pouco. O governo paga antes as emendas destinadas a prefeitos aliados? É o desenho de Brollo e Nannicini (2012) para as transferências federais, e responde à hipótese B (com quem o governo negocia: prefeitos). O `chamberofdeputiesBrazil` tem os candidatos e eleitos (`candidatos_municipais`), mas **não os votos** de prefeito: falta baixar a votação por candidato do TSE.
- **Fecha:** cortes de data (a vedação eleitoral em julho) atingem todos ao mesmo tempo e mudam muita coisa junto (campanha, ausência no plenário). Pisos de valor por indicação (R$ 200 mil e R$ 400 mil) geram agrupamento no piso, não descontinuidade.

### 3.7 Variáveis instrumentais (cap. 15)

- **Supõe:** um z que muda o pagamento (ou a data da votação) e só afeta o voto por esse caminho.
- **Abre (com defesa cuidadosa):** (a) o **prazo das MPs** como instrumento para a data das votações-chave; (b) um instrumento de **participação × ritmo** (*shift-share*): a composição da carteira de cada deputado (fração na saúde fundo a fundo, no Pix, em convênios, decidida na indicação do ano anterior) vezes o ritmo nacional de cada caminho na semana. Ele prevê quando o deputado recebe sem depender da fidelidade dele (Borusyak, Hull e Jaravel, 2022).
- **Fecha:** impedimentos técnicos da prefeitura parecem bons instrumentos, mas a prefeitura aliada do deputado governista tem menos impedimento: a exclusão falha.

### 3.8 Controle sintético

- **Supõe:** uma combinação de unidades não tratadas reproduz a trajetória da tratada antes do evento.
- **Abre:** partidos como unidades (26 a 35 por governo) para os eventos de gabinete: PP e Republicanos (set./2023) contra um "partido sintético" feito dos demais.
- **Fecha:** poucos períodos antes do evento com pagamento datado (a série boa começa em 2016); partidos que mudam de nome e se fundem (usar a linhagem da sigla).

### 3.9 Escolha binária e duração (caps. 7 e 17)

- **Abre:** o voto é binário (probabilidade linear, logit, probit); a fila é um tempo até o pagamento (modelo de duração, com partes ainda não pagas como observações censuradas).
- **Cuidado:** com efeitos fixos de alta dimensão, o logit tem o problema dos parâmetros incidentais; a probabilidade linear com efeitos fixos é o padrão, com o logit como robustez.

---

## 4. Seleção, heterogeneidade e outros vieses: o que olhar em qualquer desenho

| Problema | Onde aparece nos nossos dados | Como reduzir |
|---|---|---|
| **Seleção de quem é observado** | Deputados-ano com menos de 20 votações saem da amostra: 21% em 2010, 18% em 2012, 16% em 2014, 19% em 2016 (anos de eleição, deputados em campanha). Ministros licenciados e suplentes entram e saem | Painéis com os mesmos deputados; relatar o atrito por grupo; limites de Lee (2009) quando o atrito pode depender do tratamento; não cortar por número de votos no desenho principal |
| **Seleção da pauta** | Só vemos as votações que chegaram ao plenário e que o governo orientou (o funil do 3-c.2) | Votações de interesse definidas ex ante; estudar o funil como resultado |
| **Seleção no tratamento** | Quem recebe antes é escolhido pelo governo (é o objeto da pesquisa) | Tratamento medido antes do resultado; grupos pré-determinados; placebos com o pagamento depois |
| **Heterogeneidade não observada fixa** | Ideologia, habilidade, base eleitoral | Efeito fixo de deputado |
| **Heterogeneidade que muda no tempo** | Ambição: quem vai disputar prefeitura quer emenda para a sua cidade e falta às votações; troca de partido | Marcar candidatos a prefeito (`candidatos_municipais`); controlar a janela de troca partidária |
| **Heterogeneidade de efeitos** | O efeito do pagamento pode ser diferente para quem depende de poucos municípios (`hhi_municipios`), para novatos, por região | Interações pré-especificadas (cap. 7); estimadores de DiD robustos; não fazer subgrupos depois de olhar |
| **Confusão com o calendário** | Ano eleitoral (vedação e ausências), dezembro, LOA tardia, suspensão do STF em cima da vedação | Efeitos fixos de semana ou mês; comparações dentro do mesmo calendário |
| **Medida que muda no tempo** | "Seguir o governo" depende da pauta de cada governo; a orientação tem fontes diferentes (oficial, líder) | Resultados comparáveis entre governos (seguir o partido contra o governo; posição na fila); fonte da orientação como robustez |
| **Interferência entre unidades** | Acordos coletivos: pagar a bancada inteira muda o voto do líder e dos colegas | Subir a unidade para partido ou Casa; não supor que cada deputado responde só ao próprio pagamento |

---

## 5. Resumo: as portas

| Método | Porta | O que abre | O que falta |
|---|---|---|---|
| Antes × depois / série interrompida | **fechada** para a regra | eventos diários dentro de um governo | — |
| MQO com controles | entreaberta | sensibilidade a controles | candidatura a prefeito, redutos (já existem) |
| Efeitos fixos | **aberta** | deputado, votação, município × ano | — |
| Diferenças em diferenças | **aberta com dose** | 2014 com dose; gabinetes; lados no Dilma 2 × Temer; tipos de emenda | SIGA 2008-2013; voto do impeachment no P1 |
| Estudo de evento | **aberta** | votações de data fixada por outros; prazos de MP | lista de votações e vencimentos de MP |
| Regressão descontínua | **aberta com dado novo** | eleições municipais apertadas | votos de prefeito do TSE |
| Variáveis instrumentais | entreaberta | prazo de MP; participação × ritmo | defesa da exclusão |
| Controle sintético | entreaberta | partidos nos eventos de gabinete | — |
| Comparação Dilma 2 × Temer | **aberta para o efeito do governo**, fechada para a regra | calibração; DiD por lado | ordens bancárias de 2015 |
| Comparação por ciclos (2010 × 2014) | **fechada** sem dose (um ano tratado) | — | dose com SIGA 2008-2013 |

**O que isso muda nas prioridades do DESENHO.md:** o Desenho 1 (a fila com efeitos fixos de município × ano) continua o principal, porque não depende de nenhum dado que falta. A hipótese A ganha um caminho concreto (2014 com dose), que depende de baixar o SIGA de 2008 a 2013. O Dilma 2 × Temer entra como calibração do "efeito governo". A regressão descontínua nas eleições municipais é o desenho novo mais promissor para a hipótese B.

## Referências citadas

- Borusyak, K.; Hull, P.; Jaravel, X. (2022). Quasi-experimental shift-share research designs. *Review of Economic Studies*.
- Brollo, F.; Nannicini, T. (2012). Tying your enemy's hands in close races: the politics of federal transfers in Brazil. *American Political Science Review*.
- Callaway, B.; Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. *Journal of Econometrics*.
- Conley, T. G.; Taber, C. R. (2011). Inference with "difference in differences" with a small number of policy changes. *Review of Economics and Statistics*.
- de Chaisemartin, C.; D'Haultfœuille, X. (2020). Two-way fixed effects estimators with heterogeneous treatment effects. *American Economic Review*.
- Goodman-Bacon, A. (2021). Difference-in-differences with variation in treatment timing. *Journal of Econometrics*.
- Lee, D. S. (2009). Training, wages, and sample selection: estimating sharp bounds on treatment effects. *Review of Economic Studies*.
