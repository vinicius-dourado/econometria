# Wooldridge, capítulos 2 e 3: regressão simples e múltipla

Segunda etapa da trilha de estudo do laboratório, depois do [capítulo 1](../cap01-introducao). Cobre os capítulos 2 e 3 de Jeffrey Wooldridge, *Introdução à Econometria: Uma Abordagem Moderna* (7ª edição, tradução da Cengage).

**Comece pelo notebook** [`cap02-03-regressao.ipynb`](cap02-03-regressao.ipynb), que dá para abrir direto no Colab:

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vinicius-dourado/econometria/blob/main/wooldridge/cap02-03-regressao/cap02-03-regressao.ipynb)

Ele segue a ordem do livro, começa cada parte explorando os dados e explica cada termo e cada número. Os scripts abaixo são a versão para rodar no terminal.

## Conteúdo

| Tema | Seções do livro | Script |
|---|---|---|
| Regressão simples: MQO, valores previstos, resíduos, R², unidades, logaritmos, não viés, erro-padrão | 2.1 a 2.5 | [`codigo/01_regressao_simples.py`](codigo/01_regressao_simples.py) |
| Regressão múltipla: *ceteris paribus*, parcializar, R², multicolinearidade, σ̂ | 3.1, 3.2, 3.4 | [`codigo/02_regressao_multipla.py`](codigo/02_regressao_multipla.py) |
| Viés de variável omitida e variáveis irrelevantes | 3.3 | [`codigo/03_vies_variavel_omitida.py`](codigo/03_vies_variavel_omitida.py) |
| Gabarito dos exercícios (C1, C3 e C4 do cap. 2; C1 e C2 do cap. 3; dois extras) | — | [`codigo/04_exercicios_gabarito.py`](codigo/04_exercicios_gabarito.py) |

Cada script imprime os resultados e, logo abaixo de cada um, linhas começando com `->` que dizem o que o número significa.

## Dados

Todas as bases vêm do pacote Python [`wooldridge`](https://pypi.org/project/wooldridge/), que traz os dados do livro: WAGE1, CEOSAL1, GPA1, WAGE2, 401K, SLEEP75, BWGHT e HPRICE1. Não é preciso baixar nada.

## Como rodar

```bash
pip install -r requirements.txt          # na raiz do repositório
cd wooldridge/cap02-03-regressao
python codigo/rodar_tudo.py              # roda tudo, em ordem
```

As figuras vão para `resultados/`, e a saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Status

Concluído. Os coeficientes dos exemplos do livro (2.3, 2.4, 2.10, 2.11, 3.1 e 3.2) foram reproduzidos.
