# Script R dos autores traduzido para Python

Tradução feita por Vinicius do script `govandopp_congruent_government.R` (Dataverse
doi:10.7910/DVN/IEK5UG), que acompanha Pereira, Bertholini e Melo (Government and
Opposition, 2022/2023). Roda com os arquivos originais do Dataverse, colocados em
`dados/` (ignorada pelo git): `dataset_coalmngm_brazil_v8.xlsx`, `ICG_scores.rds` e
`govs_LA.rds`.

    python codigo/rodar_tudo.py

## O que sai

| Arquivo | O que mostra |
|---|---|
| `resultados/figura1_ideologia_america_latina.png` | Diferença ideológica entre Executivo e Legislativo, um ponto por governo latino-americano |
| `resultados/figura2_distancia_coalizao_congresso.png` | Distância ideológica entre a coalizão e o Congresso, 1988-2017 |
| `resultados/figura3_custos_de_governo.png` | ICG de 0 a 100 dividido entre presidente e coalizão, 1995-2016 |
| `resultados/mandatos_medias.csv` | Médias por mandato que acompanham a figura 3 |

## Atenção: este script não calcula o ICG

O script lê o ICG pronto (`ICG_scores.rds`, coluna `ICG100`). Ele não refaz a análise
de componentes principais e não mexe nas emendas, no gasto nem nos ministérios. Por
isso ele não mostra como os autores trataram os dados brutos. A única conta própria
dele é a divisão entre presidente e coalizão (`coal_PIE`, média da fatia do gasto e
da fatia dos ministérios dos aliados, suavizada pela tendência de 12 meses).

As médias por mandato da série de 2022 (36,8 / 58,1 / 90,4 / 95,2 / 88,5 de FHC 1 a
Dilma 1) não são as da RAP 2017 (14,1 / 37,2 / 63,3 / 69,1 / 76,0). A série de 2022
foi reescalada de 0 a 100 num período maior (1995-2016), então os níveis mudam.
A ordem também muda no fim: na RAP, Dilma 1 é o governo mais caro; na série de
2022, Lula 2 passa à frente de Dilma 1.
