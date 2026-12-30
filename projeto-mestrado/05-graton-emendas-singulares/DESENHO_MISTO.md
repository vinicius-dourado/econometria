# Um desenho causal para a barganha, com etapa qualitativa

**Em uma frase:** a eleição tira a cadeira de alguns deputados, mas a emenda deles continua no orçamento e continua obrigatória. Se o governo passa a pagar mais tarde só porque o autor perdeu o voto, a ordem de pagamento responde ao poder de voto.

## 1. Por que os desenhos anteriores travavam

Eles procuravam o efeito de uma **regra nacional** (2014). Ela atingiu todos os deputados ao mesmo tempo, e não sobra grupo de comparação. A saída é trocar a pergunta: em vez de "o que a regra causou?", perguntar **"depois da regra, o governo ainda usa a emenda para barganhar?"**. Para isso basta um acaso que mude o valor do deputado para o governo e não mude a emenda.

| Acaso | O que muda | Situação |
|---|---|---|
| **Perder a reeleição** | o autor deixa de ter voto; a emenda é a mesma | **testado aqui, desenho principal** |
| Troca de presidente, mesmo deputado e município | quem é governo e quem é oposição | testado ([MOEDAS](MOEDAS.md), seção 7); apoio |
| Entrar no ministério no meio do governo | posição do partido | testado, sem efeito claro |
| Data de votação marcada por outros | urgência do governo | ideia para depois |

## 2. O desenho principal

A emenda paga em 2023 foi escrita em 2022, por deputados da legislatura anterior. Um [estudo da Câmara](https://www2.camara.leg.br/orcamento-da-uniao/estudos/2018/et19-2018-orcamento-impositivo-2013-execucao-de-emendas-de-ex-parlamentar) conclui que a obrigação de executar não muda quando o autor vira ex-parlamentar.

- **Tratamento:** perder a reeleição.
- **Resultado:** posição na fila (0 = primeiro a receber, 100 = último), entre empenhos do mesmo mês e tipo, na saúde.
- **Comparação:** derrotados e reeleitos, antes e depois da eleição, cada deputado contra ele mesmo.
- **Reforço:** só os que ficaram perto da última vaga da lista, onde ganhar ou perder tem muito de sorte.

## 3. O que os dados já mostram

![Perder a cadeira](resultados/fig6_perder_a_cadeira.png)

Números na [tabela 19](resultados/tab19_perder_a_cadeira.md):

| Eleição de 2022 | Derrotados recuam na fila | IC 95% |
|---|---|---|
| Todos (385 deputados, 97 derrotados) | **15 posições** | 11 a 19 |
| Comparando dentro do mesmo partido | 17 | 13 a 20 |
| Só quem ficou a até 15% da última vaga (72) | 14 | 6 a 22 |

- **Antes da eleição não havia diferença:** 0,2 posição em 2020 e 0,8 em 2021, em relação a 2022.
- **Em 2018 o efeito existe, mas é menor:** 4,5 posições (1,2 a 7,8), e não se confirma perto da última vaga (1,0; −4,4 a 6,5).
- **Um sinal de barganha:** em 2022 o efeito é de 19 posições nos partidos fora do bloco do PT e do PL. No bloco do PT é zero (0,4), mas com só 7 derrotados.

### O ponto fraco

Bem em cima da última vaga, o resultado **não aparece**. Entre quem ficou a até 5%, a diferença é de 2,3 posições (p = 0,733, 29 deputados). A regressão descontínua clássica dá 1,7, com intervalo de −18 a 15. O intervalo é tão largo que não confirma nem descarta. Portanto, hoje a força do desenho vem do **antes e depois**, e não da descontinuidade.

## 4. O que ainda ameaça a conclusão

| Ameaça | Como enfrentar |
|---|---|
| O derrotado perde também gabinete e equipe, e cobra menos o ministério | é a principal. Comparar etapas que dependem do gabinete com o pagamento puro, e usar as entrevistas |
| Em 2023 mudou também o presidente | a conta dentro do mesmo partido reduz o risco; 2027 resolve |
| Derrotados têm outra trajetória | andavam juntos de 2020 a 2022 |
| Escolhemos a medida depois de ver os dados | plano fixado antes de 2027 |

## 5. A oportunidade de 2027

Lula [foi reeleito em outubro](https://www.tse.jus.br/comunicacao/noticias/2026/Outubro/presidente-do-tse-anuncia-reeleicao-de-lula-e-faz-balanco-do-2o-turno-das-eleicoes-2026). Em 2027 o presidente será o **mesmo**, e só a cadeira muda. É o teste que faltou em 2023.

Dos autores de emenda de 2026 que tentaram a reeleição, 397 estão na nossa base e **106 perderam**. A até 15% da última vaga há 110, com 43 derrotados.

### Plano de análise (rascunho de 30/12/2026, antes de qualquer pagamento de 2027)

1. **Hipótese:** derrotados em 2026 recuam na fila em 2027.
2. **Amostra:** autores de emendas individuais da saúde (fundo a fundo) em 2026 e 2027 que concorreram à reeleição.
3. **Medida principal:** posição na fila, como no `codigo/12_perder_a_cadeira.py`. Secundária: pago em até 60 dias.
4. **Conta principal:** antes e depois, com efeito fixo de deputado e de partido × ano, 2024 a 2027, erros agrupados por deputado.
5. **Confirma** se o efeito for positivo e o IC de 95% não incluir zero. **Enfraquece a tese** se o IC de 90% ficar todo abaixo de 5 posições.
6. **Reforços já definidos:** até 15% da última vaga; teste de 2024 e 2025 contra 2026; partidos do governo, da oposição e do centro em separado.
7. **Quando:** a conta que vale é a de março de 2028, com o ano de 2027 completo. A de setembro de 2027 só confere os dados.

### Calendário

O texto precisa estar quase pronto em **maio de 2028**, e a defesa vai até o fim de 2028. O ano de 2027 cabe inteiro.

| Quando | O quê |
|---|---|
| Janeiro de 2027 | revisar o plano com a orientação e registrá-lo em site público (OSF), antes dos pagamentos de 2027 |
| Janeiro a junho de 2027 | escrever o capítulo com 2018 e 2022; submeter as entrevistas ao comitê de ética, se o programa exigir; enviar os pedidos pela Lei de Acesso |
| Setembro de 2027 | primeira leitura de 2027, só para conferir os dados, sem mudar o plano |
| Agosto a dezembro de 2027 | entrevistas, com pares escolhidos pelos dados |
| Janeiro a março de 2028 | fechar os dados de 2027 e rodar a conta final, já com os 60 dias de espera dos últimos empenhos |
| Março a maio de 2028 | juntar as duas partes e fechar o texto |

Se 2027 falhar por falta de dados, 2022 segue como resultado principal e 2018 como replicação. O capítulo já estará escrito.

## 6. A etapa qualitativa

O número mostra **que** o derrotado espera mais. A parte qualitativa mostra **como** isso acontece, e enfrenta a principal ameaça (barganha ou falta de equipe?).

1. **Escolher casos pelos dados.** Pares da mesma lista, um reeleito por pouco e um derrotado por pouco, com fila parecida antes. Somar casos que contrariam a regra: derrotado que recebeu rápido e reeleito que esperou.
2. **Entrevistar** assessores de orçamento dos dois lados, ex-deputados, Ministério da Saúde, Fundo Nacional de Saúde e Secretaria de Relações Institucionais.
3. **Pedir documentos pela Lei de Acesso à Informação:** quem define a ordem de pagamento, com que critério e se existe lista de prioridade.
4. **Dizer antes o que cada explicação prevê:**

| Se for... | Esperamos encontrar |
|---|---|
| Barganha | prioridade definida fora da área técnica; pedidos de deputados com voto sendo atendidos; centro mais afetado |
| Falta de equipe | atraso por pendência de documento; ordem definida só pela área técnica; efeito igual em todos os partidos |

## 7. O que poderemos afirmar

- **Hoje:** "depois da eleição de 2022, emendas da saúde de deputados derrotados foram para trás na fila em relação às dos reeleitos, sem diferença anterior". É um resultado causal **se** aceitarmos que os dois grupos seguiriam juntos sem a derrota.
- **Com 2027 e as entrevistas:** "o governo usa o tempo de pagamento como moeda, mesmo com a emenda obrigatória".
- **Continua fora de alcance:** dizer que a regra de 2014 *causou* a mudança.

Para refazer: `pip install rdrobust` e `python codigo/12_perder_a_cadeira.py`.
