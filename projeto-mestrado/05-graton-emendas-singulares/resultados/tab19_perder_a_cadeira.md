# Tabela 19. Perder a reeleição e a posição na fila (emendas individuais da saúde)

0 = primeiro a receber, 100 = último, entre empenhos do mesmo mês, ação e modalidade. Positivo = perdeu a cadeira e passou a esperar mais.
Diferença em diferenças com efeito fixo de deputado e de ano, erros agrupados por deputado.

| Eleição | Comparação | Efeito na fila | IC 95% | p | Pago em até 60 dias (p.p.) | p | Dias | p | Deputados (perderam) |
|---|---|---|---|---|---|---|---|---|---|
| 2022 | Todos | 15,2 | 11,3 a 19,2 | 0,000 | -9,5 | 0,000 | 12,9 | 0,001 | 385 (97) |
| 2022 | Mesmo partido e ano | 16,6 | 12,9 a 20,2 | 0,000 | -9,8 | 0,000 | 15,4 | 0,000 | 385 (97) |
| 2022 | A até 30% da última vaga | 13,2 | 8,0 a 18,5 | 0,000 | -9,6 | 0,002 | 13,6 | 0,004 | 150 (62) |
| 2022 | A até 15% da última vaga | 13,9 | 6,1 a 21,8 | 0,001 | -15,0 | 0,002 | 20,9 | 0,005 | 72 (32) |
| 2022 | PT, PCdoB e PV | 0,4 | -10,1 a 10,8 | 0,946 | 0,2 | 0,937 | 3,5 | 0,746 | 58 (7) |
| 2022 | PL | 9,4 | -2,1 a 20,9 | 0,109 | -4,0 | 0,598 | 33,3 | 0,008 | 67 (9) |
| 2022 | Demais partidos | 19,3 | 15,1 a 23,4 | 0,000 | -11,6 | 0,000 | 13,5 | 0,001 | 260 (81) |
| 2018 | Todos | 4,5 | 1,2 a 7,8 | 0,007 | -6,8 | 0,000 | 20,0 | 0,006 | 386 (143) |
| 2018 | Mesmo partido e ano | 3,5 | 0,2 a 6,9 | 0,040 | -6,3 | 0,000 | 17,1 | 0,015 | 386 (143) |
| 2018 | A até 30% da última vaga | 2,1 | -2,3 a 6,4 | 0,344 | -3,7 | 0,069 | 16,5 | 0,073 | 173 (84) |
| 2018 | A até 15% da última vaga | 1,0 | -4,4 a 6,5 | 0,704 | -4,0 | 0,132 | 12,2 | 0,260 | 106 (55) |

## Antes da eleição eles andavam juntos? Diferença de quem perdeu em relação ao ano da eleição

| Eleição | Ano | Diferença | IC 95% | p |
|---|---|---|---|---|
| 2022 | 2020 | 0,2 | -4,5 a 4,8 | 0,942 |
| 2022 | 2021 | 0,8 | -4,9 a 6,4 | 0,794 |
| 2022 | 2023 (depois) | 16,2 | 10,9 a 21,5 | 0,000 |
| 2018 | 2016 | 0,0 | -4,3 a 4,4 | 0,986 |
| 2018 | 2017 | 1,5 | -2,8 a 5,9 | 0,495 |
| 2018 | 2019 (depois) | 5,6 | 1,4 a 9,9 | 0,010 |

## Perto da última vaga, só o ano seguinte à eleição

Diferença simples entre quem perdeu e quem ganhou, com p por sorteio.

| Eleição | Distância da última vaga | Diferença na fila | p | Perderam | Ganharam | Mesma conta antes da eleição | p |
|---|---|---|---|---|---|---|---|
| 2022 | até 5% | 2,3 | 0,733 | 11 | 18 | 8,3 | 0,139 |
| 2022 | até 10% | 11,0 | 0,016 | 22 | 28 | 8,0 | 0,051 |
| 2022 | até 15% | 15,1 | 0,000 | 32 | 40 | 2,7 | 0,401 |
| 2022 | até 20% | 13,0 | 0,000 | 41 | 56 | 2,7 | 0,387 |
| 2022 | até 30% | 13,7 | 0,000 | 62 | 88 | 1,0 | 0,701 |
| 2018 | até 5% | -1,5 | 0,656 | 21 | 17 | -0,1 | 0,991 |
| 2018 | até 10% | 1,6 | 0,593 | 44 | 34 | 3,3 | 0,347 |
| 2018 | até 15% | 2,8 | 0,268 | 55 | 51 | 0,7 | 0,816 |
| 2018 | até 20% | 2,6 | 0,264 | 62 | 69 | 1,8 | 0,507 |
| 2018 | até 30% | 4,0 | 0,044 | 84 | 89 | 1,7 | 0,440 |

## Regressão descontínua clássica (reta de cada lado, rdrobust)

| Eleição | Salto na vaga | IC 95% robusto | p | Janela | n |
|---|---|---|---|---|---|
| 2022 | 1,7 | -17,7 a 15,0 | 0,872 | 19% | 95 |
| 2018 | -4,2 | -13,2 a 2,0 | 0,149 | 20% | 130 |

## Para 2027 (ainda não observado)

Autores de emenda de 2026 que concorreram à reeleição em 2026: 397; perderam 106. A até 15% da última vaga: 110 (43 perderam).
