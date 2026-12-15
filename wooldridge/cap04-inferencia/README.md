# Wooldridge, capítulo 4: inferência na regressão múltipla

Terceira etapa da trilha de estudo do laboratório, depois dos [capítulos 2 e 3](../cap02-03-regressao). Cobre o capítulo 4 de Jeffrey Wooldridge, *Introdução à Econometria: Uma Abordagem Moderna* (7ª edição, tradução da Cengage): teste t, p-valor, intervalos de confiança, testes de combinações de parâmetros e teste F.

**Comece pelo notebook** [`cap04-inferencia.ipynb`](cap04-inferencia.ipynb), que dá para abrir direto no Colab:

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vinicius-dourado/econometria/blob/main/wooldridge/cap04-inferencia/cap04-inferencia.ipynb)

Ele segue a ordem do livro, começa cada exemplo explorando os dados e explica cada termo e cada número. Os scripts abaixo são a versão para rodar no terminal.

## Conteúdo

| Tema | Seções do livro | Script |
|---|---|---|
| Distribuição t, teste unilateral e bilateral, p-valor, β igual a outro número, significância estatística × econômica | 4.1 e 4.2 | [`codigo/01_teste_t.py`](codigo/01_teste_t.py) |
| Intervalos de confiança, o que "95%" quer dizer, teste de uma combinação linear (reparametrização) | 4.3 e 4.4 | [`codigo/02_intervalo_confianca.py`](codigo/02_intervalo_confianca.py) |
| Teste F de exclusão, mesma amostra, significância geral, F = t², restrições lineares gerais, como apresentar resultados | 4.5 e 4.6 | [`codigo/03_teste_f.py`](codigo/03_teste_f.py) |
| Gabarito dos exercícios em computador C1, C2, C3, C5, C6 e C8 | — | [`codigo/04_exercicios_gabarito.py`](codigo/04_exercicios_gabarito.py) |

Cada script imprime os resultados e, logo abaixo de cada um, linhas começando com `->` que dizem o que o número significa.

## Dados

Todas as bases vêm do pacote Python [`wooldridge`](https://pypi.org/project/wooldridge/): WAGE1, GPA1, MEAP93, CAMPUS, HPRICE2, 401K, JTRAIN, RDCHEM, TWOYEAR, MLB1, BWGHT e HPRICE1 nos exemplos; VOTE1, LAWSCH85, HPRICE1, MLB1, WAGE2 e 401KSUBS nos exercícios. Não é preciso baixar nada.

## Como rodar

```bash
pip install -r requirements.txt          # na raiz do repositório
cd wooldridge/cap04-inferencia
python codigo/rodar_tudo.py              # roda tudo, em ordem
```

As figuras vão para `resultados/`, e a saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Status

Concluído. Reproduz os Exemplos 4.1 a 4.10 do livro, o exemplo de TWOYEAR da seção 4.4, o de MLB1 da seção 4.5 (F = 9,55) e o de HPRICE1 de restrições lineares gerais. A numeração dos exercícios em computador foi assumida a partir da edição em inglês e ainda precisa ser conferida com a 7ª edição em português.
