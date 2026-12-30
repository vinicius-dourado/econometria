# Laboratório de econometria

Repositório para replicar artigos científicos e exercícios do livro de Wooldridge, em Python.

## Organização

- `artigos/<autores-ano-tema>/`: uma pasta por artigo replicado.
- `wooldridge/capNN-<tema>/`: uma pasta por etapa da trilha de estudo do livro de Wooldridge.
- `projeto-mestrado/NN-<tema>/`: aplicações da trilha à pesquisa de mestrado (emendas parlamentares e gestão de coalizão).

O laboratório é feito para quem está aprendendo econometria. Cada pasta tem:

- `README.md`: referência, origem dos dados, especificações e status da replicação;
- `GUIA.md`: guia didático que usa o exemplo replicado para ensinar os métodos, com exercícios;
- `codigo/`: scripts da replicação e das lições do guia;
- `resultados/`: tabelas e figuras geradas. Os dados brutos ficam em `dados/` e não vão para o Git quando a licença não permite redistribuição.

## Ambiente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Replicações

| Pasta | Referência | Métodos ensinados | Status |
|---|---|---|---|
| [artigos/botelho-madeira-rangel-2015-discriminacao-notas](artigos/botelho-madeira-rangel-2015-discriminacao-notas) | Botelho, Madeira e Rangel (2015), *Racial Discrimination in Grading: Evidence from Brazil*, AEJ: Applied | Viés de variável omitida, efeitos fixos, cluster, erro de medida, IV/GMM, probabilidade linear, interações e placebos ([guia](artigos/botelho-madeira-rangel-2015-discriminacao-notas/GUIA.md)) | Replicado |

## Trilha do Wooldridge

Estudo guiado de *Introdução à Econometria* (7ª edição, tradução da Cengage), com as bases do próprio livro, antes do projeto final (a replicação acima). Ordem: caps. 1, 2-3, 4, 7, 8, 9, 13-14, 15.

| Pasta | Capítulos | Conteúdo | Status |
|---|---|---|---|
| [wooldridge/cap01-introducao](wooldridge/cap01-introducao) | 1 | O que é econometria, tipos de dados (corte transversal, série temporal, cortes agrupados, painel), causalidade e *ceteris paribus* ([guia](wooldridge/cap01-introducao/GUIA.md)) | Concluído |
| [wooldridge/cap02-03-regressao](wooldridge/cap02-03-regressao) | 2 e 3 | Regressão simples e múltipla, MQO, R², logaritmos, viés de variável omitida ([notebook no Colab](https://colab.research.google.com/github/vinicius-dourado/econometria/blob/main/wooldridge/cap02-03-regressao/cap02-03-regressao.ipynb)) | Concluído |
| [wooldridge/cap04-inferencia](wooldridge/cap04-inferencia) | 4 | Teste t, p-valor, intervalos de confiança, combinações de parâmetros, teste F, significância estatística × econômica ([notebook no Colab](https://colab.research.google.com/github/vinicius-dourado/econometria/blob/main/wooldridge/cap04-inferencia/cap04-inferencia.ipynb)) | Concluído |

## Projeto de mestrado

Aplicações dos métodos da trilha à pergunta do mestrado, com as votações do `chamberofdeputiesBrazil` e as emendas do gold do `emendas-parlamentares`.

| Pasta | Capítulos usados | Conteúdo | Status |
|---|---|---|---|
| [projeto-mestrado/01-experimentos-caps-02-03](projeto-mestrado/01-experimentos-caps-02-03) | 2 e 3 | Apoio ao governo antes e depois da EC 86, ritmo de pagamento das emendas e apoio, quem entra no RP-8/RP-9, outras moedas, quem recebe primeiro e o pagamento antes das votações apertadas (dados do gold do emendas-parlamentares, com a data de cada pagamento) ([guia](projeto-mestrado/01-experimentos-caps-02-03/GUIA.md)) | Exploratório |
| [projeto-mestrado/02-inferencia-cap-04](projeto-mestrado/02-inferencia-cap-04) | 4 (com prévia de 8, 12 e 13-14) | Testes t e F, intervalos de confiança, combinações lineares e erros-padrão realistas (agrupados, HC1, Newey-West) aplicados aos achados da pasta 01, com o quadro do que sobrevive ([guia](projeto-mestrado/02-inferencia-cap-04/GUIA.md)) e o desenho de pesquisa revisto ([desenho](projeto-mestrado/02-inferencia-cap-04/DESENHO.md), [métodos × portas](projeto-mestrado/02-inferencia-cap-04/METODOS.md)) | Exploratório |
| [projeto-mestrado/03-indice-custo-governo](projeto-mestrado/03-indice-custo-governo) | — (índices compostos, componentes principais, séries temporais) | Réplica do Índice de Custo de Governo de Bertholini e Pereira (2017) com os dados dos autores, três problemas achados na planilha, extensão até nov/2026 com dados públicos (Portal da Transparência, gold) e versão sem emendas ([guia](projeto-mestrado/03-indice-custo-governo/GUIA.md)) | Réplica e extensão concluídas |
| [projeto-mestrado/04-custo-e-governabilidade](projeto-mestrado/04-custo-e-governabilidade) | 14 (prévia: efeitos fixos), com 4, 10, 12 e 13 | O custo de governo (ICG e cada componente) se relaciona com o apoio da base nas votações? Painel deputado × mês 2007-2026 com efeitos fixos de deputado × governo, erros agrupados por deputado e mês, defasagens e placebos ([guia](projeto-mestrado/04-custo-e-governabilidade/GUIA.md)) | Exploratório |
| [projeto-mestrado/05-graton-emendas-singulares](projeto-mestrado/05-graton-emendas-singulares) | 17 (prévia: probit e Heckman), com 13 e 14 | Réplica de Graton, Bonacim e Sakurai (2020): o governo executa mais as emendas de quem vota com ele? E isso mudou com a execução obrigatória, em 2014? Emendas singulares 2002-2020 ([guia](projeto-mestrado/05-graton-emendas-singulares/GUIA.md)) | Exploratório |
