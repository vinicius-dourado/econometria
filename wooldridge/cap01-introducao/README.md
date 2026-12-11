# Wooldridge, capítulo 1: a natureza da econometria e dos dados econômicos

Ponto de partida da trilha de estudo do laboratório. Cobre o capítulo 1 de Jeffrey Wooldridge, *Introdução à Econometria: Uma Abordagem Moderna* (7ª edição, tradução da Cengage).

**Comece pelo [GUIA.md](GUIA.md)**: ele explica cada termo e cada número, na ordem do livro. Não há regressões neste capítulo; as lições usam só contagens, médias e correlações.

## Conteúdo

| Tema | Seções do livro | Script |
|---|---|---|
| O que é econometria; modelo econômico × modelo econométrico | 1.1, 1.2 | (só no guia) |
| Os quatro tipos de dados: corte transversal, série temporal, cortes agrupados, painel | 1.3 | [`codigo/01_tipos_de_dados.py`](codigo/01_tipos_de_dados.py) |
| Causalidade, *ceteris paribus*, experimento aleatório × dados observacionais | 1.4 | [`codigo/02_causalidade_ceteris_paribus.py`](codigo/02_causalidade_ceteris_paribus.py) |
| Gabarito dos exercícios em computador C1 a C6 | — | [`codigo/03_exercicios_gabarito.py`](codigo/03_exercicios_gabarito.py) |

Cada script imprime os resultados e, logo abaixo de cada um, linhas começando com `->` que dizem o que o número significa.

## Dados

Todas as bases vêm do pacote Python [`wooldridge`](https://pypi.org/project/wooldridge/): WAGE1, PRMINWGE, HPRICE3, WAGEPAN, CRIME2, WAGE2, JTRAIN2, JTRAIN3, BWGHT, MEAP01, FERTIL2 e COUNTYMURDERS. Não é preciso baixar nada.

## Como rodar

```bash
pip install -r requirements.txt          # na raiz do repositório
cd wooldridge/cap01-introducao
python codigo/rodar_tudo.py              # roda tudo, em ordem
```

As figuras vão para `resultados/`, e a saída completa está em [`resultados/saida_completa.txt`](resultados/saida_completa.txt).

## Status

Concluído. A numeração dos exercícios C1 a C4 foi conferida com a 6ª edição em inglês; C5 e C6 e a correspondência com a 7ª edição em português ainda precisam ser confirmadas com o livro.
