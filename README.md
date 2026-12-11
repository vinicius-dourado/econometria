# Laboratório de econometria

Repositório para replicar artigos científicos e exercícios do livro de Wooldridge, em Python.

## Organização

- `artigos/<autores-ano-tema>/`: uma pasta por artigo replicado.
- `wooldridge/capNN-<tema>/`: uma pasta por etapa da trilha de estudo do livro de Wooldridge.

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
| [wooldridge/cap02-03-regressao](wooldridge/cap02-03-regressao) | 2 e 3 | Regressão simples e múltipla, MQO, R², logaritmos, viés de variável omitida ([guia](wooldridge/cap02-03-regressao/GUIA.md)) | Concluído |
