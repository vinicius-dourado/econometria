# Projeto de mestrado: o Índice de Custo de Governo (ICG), reconstruído de 2007 a 2026

Reconstrução do **Índice de Custo de Governo** de Bertholini e Pereira (2017), que mede quanto o presidente "gasta" para manter a coalizão: número de ministérios, gasto dos ministérios e emendas individuais executadas. O artigo cobre janeiro de 1995 a dezembro de 2013. Aqui o trabalho tem duas partes:

1. **Réplica de 1995-2013** com os dados dos próprios autores, conferida contra o publicado. Fica como registro: a planilha dos autores tem emendas com unidade errada em 1999-2005, e 2002-2005 não tem conserto.
2. **Reconstrução de janeiro de 2007 (Lula 2) a novembro de 2026**, com os problemas tratados e quatro versões do índice: a original, uma ajustada (gasto sem Previdência, em % do PIB), a ajustada **sem emendas** (desde a LDO 2014 a execução das emendas individuais é obrigatória, então o volume pago deixou de ser escolha do governo) e uma versão **de coalizão** (só ministérios entregues a aliados e só emendas que o governo ainda escolhe pagar).

- [GUIA.md](GUIA.md): o guia didático. Explica cada passo (padronização, logaritmo, componentes principais, escala 0-100, média móvel, deflação, % do PIB, emenda de séries, reponderação) com os números daqui, e lê cada resultado.
- [`resultados/icg_mensal.csv`](resultados/icg_mensal.csv): a série mensal 2007-2026 com os componentes, a fonte de cada um e as quatro versões do índice.
- [`resultados/icg_medias_mandato.md`](resultados/icg_medias_mandato.md): médias por mandato, de Lula 2 a Lula 3.
- [`resultados/componentes_anuais.md`](resultados/componentes_anuais.md): os componentes por ano, 1995-2026.
- [`resultados/replica_medias_mandato.md`](resultados/replica_medias_mandato.md): a réplica de 1995-2013 contra o publicado.
- [`resultados/replica_corrigida.md`](resultados/replica_corrigida.md): a réplica de 1995-2013 com as emendas consertadas por uma fonte externa.

## Referências

- Bertholini, F.; Pereira, C. (2017). Pagando o preço de governar: custos de gerência de coalizão no presidencialismo brasileiro. *Revista de Administração Pública*, 51(4), 528-550. [doi:10.1590/0034-7612154969](https://doi.org/10.1590/0034-7612154969)
- Pereira, C.; Bertholini, F.; Melo, M. (2023). "Congruent we govern": cost of governance in multiparty presidentialism. *Government and Opposition*, 58(4), 843-861 (on-line em 2022). [doi:10.1017/gov.2022.15](https://doi.org/10.1017/gov.2022.15). Pacote de replicação: [doi:10.7910/DVN/IEK5UG](https://doi.org/10.7910/DVN/IEK5UG) (Harvard Dataverse, CC0), com a planilha mensal 1988-2017 (`dataset_coalmngm_brazil_v8.xlsx`) e os escores do ICG 1995-2016 (`ICG_scores.rds`).
- Jesus, A. L. de (2007). *Execução das emendas orçamentárias individuais: segundo mandato do Governo Fernando Henrique Cardoso (1999 a 2002) e primeiro mandato do Governo Lula (2003 a 2006)*. Monografia de especialização, Cefor/Câmara dos Deputados. [Biblioteca Digital da Câmara](https://bd.camara.leg.br/bd/items/f6a49488-0cd8-458b-804c-099f9ac2ab38). Totais anuais nominais das emendas individuais executadas, base do Prodasem, em [`insumos/emendas_executadas_jesus2007.csv`](insumos/emendas_executadas_jesus2007.csv).
- Almeida, A. (2021). Nota Técnica 53 (Ipea): gabinetes presidenciais, partido de cada ministro e proporcionalidade ministerial, de Sarney a Lula 3 (até abr/2024). Arquivos em [`insumos/gabinetes_ipea.csv`](insumos/gabinetes_ipea.csv) e [`insumos/ministros_ipea.csv`](insumos/ministros_ipea.csv).

## Dados

| Componente | Até 2013 | Depois | Observação |
|---|---|---|---|
| Ministérios | planilha dos autores (`cabinet_size`) | planilha até set/2017; depois [`insumos/ministerios_linha_do_tempo.csv`](insumos/ministerios_linha_do_tempo.csv) | contagem usual de pastas com status de ministério; cada mudança com a norma |
| Ministérios de aliados | gabinetes do Ipea | gabinetes do Ipea até abr/2024, depois o último gabinete | pastas com ministro filiado a partido, menos o partido do presidente |
| Gasto ministerial | planilha (`tot_expen`, despesa liquidada, R$ de 2014) | [Portal da Transparência](https://portaldatransparencia.gov.br/despesas/orgao), despesa liquidada por órgão superior menos a Fazenda, jan/2014 a nov/2026 ([`insumos/portal_despesa_orgao_mensal.csv`](insumos/portal_despesa_orgao_mensal.csv)) | ajustado ao nível da planilha pela razão média de jan/2014 a set/2015 |
| Gasto sem Previdência, % do PIB | planilha menos `expen_msw` | Portal menos Fazenda e Previdência | dividido pelo PIB mensal (série 4380 do BCB, [`insumos/pib_mensal_bcb4380.csv`](insumos/pib_mensal_bcb4380.csv)) |
| Emendas individuais | planilha (`tot_amen`) | planilha até dez/2015; depois a RP-6 paga por mês no gold do `emendas-parlamentares` ([`insumos/emendas_rp6_pagas_mensal.csv`](insumos/emendas_rp6_pagas_mensal.csv)) | valores em R$ de 2014 pelo IPCA (série 433 do BCB, [`insumos/ipca_mensal_bcb433.csv`](insumos/ipca_mensal_bcb433.csv)) |
| Emendas discricionárias | as individuais (antes da regra, todas eram escolha do governo) | 2017-2019 RP-7 (bancada); 2020 em diante RP-8 + RP-9 ([`insumos/emendas_pagas_por_rp_anual.csv`](insumos/emendas_pagas_por_rp_anual.csv), total anual ÷ 12); **2014-2016 faltante** | o gold não marca RP antes de 2017 |

## Problemas nos dados dos autores e o que foi feito

| Problema | Tratamento |
|---|---|
| Emendas de fev/1999 a dez/2001 exatamente 1.000 vezes maiores que a aba de origem (`emendas_mens`) | divididas por 1.000 (soma anual corrigida: R$ 1,1 / 1,5 / 1,7 bi) |
| Emendas de 2002-2005 infladas (R$ 19 a 50 bi por ano) sem fator único que conserte | na reconstrução, que começa em **jan/2007**, ficam de fora; na réplica corrigida (passo 5), substituídas pelos totais de Jesus (2007) |
| Jan/2001 com R$ 3,9 mil depois da divisão por 1.000 | faltante (passo 5) |
| Emendas não existem em 1995-1996 | faltantes (só afeta a réplica) |
| A Previdência some do gasto de out/2015 a 2016 | a partir de 2014 o gasto vem do Portal, que reclassifica o passado; e a versão ajustada tira a Previdência de todo o período |
| Inflação e crescimento da economia | valores em R$ de 2014 pelo IPCA; a versão ajustada usa % do PIB |
| Bolsonaro sem coalizão formal | a versão de coalizão conta só ministérios de aliados (0 em 2019-2020, segundo o Ipea) |

## Resultados

**Réplica (1995-2013).** Com os pesos da RAP, as médias por mandato ficam em 15,2 (FHC 1), 48,5 (FHC 2), 59,5 (Lula 1), 67,7 (Lula 2) e 76,0 (Dilma 1), contra 14,1; 37,2; 63,3; 69,1 e 76,0 no artigo. A ordem é a mesma; FHC 2 sobra 11 pontos, nos anos das emendas infladas.

**Réplica com as emendas consertadas (passo 5).** A planilha foi conferida contra duas fontes externas: Jesus (2007), com totais anuais de 1999 a 2006, e as bases de execução da LOA e de emendas que a Câmara publica para 2002-2017 (passo 0, `00_emendas_camara.py`, em [`insumos/emendas_individuais_camara_anual.csv`](insumos/emendas_individuais_camara_anual.csv)). Pelas bases da Câmara, as emendas da planilha em 2002-2005 são de 8 a 18 vezes o total de emendas individuais aprovadas na lei, o que é impossível. Em 1999-2001 e 2006 as duas fontes ficam perto (razão de 0,94 a 1,48), o que confirma a divisão por 1.000. Em 2002-2005 a planilha dá 18 a 87 vezes a fonte externa; esses anos foram substituídos pelo total da fonte externa, deflacionado e ajustado ao nível da planilha. Jan/2001 (R$ 3,9 mil depois da divisão) virou faltante. Resultado: a carga das emendas fica positiva (0,37) e as médias por mandato ficam em 19,1 / 38,4 / 50,6 / 68,5 / 74,9, contra 14,1 / 37,2 / 63,3 / 69,1 / 76,0 no artigo. FHC 2, Lula 2 e Dilma 1 ficam a 1,5 ponto; Lula 1 fica 13 abaixo, porque 2003 teve pouca emenda executada. As médias publicadas ficam mais perto (distância média de 3,3 pontos) de uma versão que só divide 1999-2001 por 1.000 e mantém 2002-2005 inflados, o que sugere que o artigo usou esses anos com o erro; a série mensal que os autores publicaram em 2022 também anda quase igual a essa versão (correlação de 0,97). Mas ela não reproduz as cargas publicadas. 1995-1996 continua sem fonte.

**Reconstrução (2007-2026).** Régua de 2007-2026: 0 = mês mais barato e 100 = mês mais caro do período (antes da média móvel). Pesos da RAP (0,619 ministérios, 0,608 gasto, 0,497 emendas), porque os pesos estimados só com 2007-2026 dão sinal negativo aos ministérios (ver o GUIA, seção 6).

| Mandato | Original | Ajustado | Ajustado sem emendas | Coalizão |
|---|---|---|---|---|
| Lula 2 | 39,8 | 52,9 | 45,2 | 35,2 |
| Dilma 1 | 51,6 | 55,7 | 48,6 | 31,5 |
| Dilma 2 (até abr/2016) | 47,4 | 52,5 | 48,8 | 49,7 |
| Temer | 41,7 | 45,4 | 33,6 | 36,2 |
| Bolsonaro | 36,0 | 38,2 | 24,2 | 33,9 |
| Lula 3 (até nov/2026) | 70,1 | 64,3 | 50,7 | 57,5 |

- **Lula 3 é o mais caro em todas as versões**, e Bolsonaro, o mais barato em três das quatro.
- **Sem as emendas a distância encolhe**: Lula 3 fica só 2 pontos acima de Dilma 1 e Dilma 2. Boa parte do "custo" de Lula 3 é a cota individual, que dobrou em 2023 e não é escolha do governo.
- **Na versão de coalizão, Bolsonaro deixa de ser o mais barato** (33,9, acima de Dilma 1): sem ministérios para aliados em 2019-2020, ele pagou em emendas de relator (RP-9): a versão de coalizão sobe de 19 em 2019 para 48 em 2020. Em 2007-2026 ministérios de aliados e emendas discricionárias andam em direções opostas (correlação −0,53).

![ICG reconstruído](resultados/fig2_icg_estendido.png)

## Como rodar

```bash
pip install -r requirements.txt
cd projeto-mestrado/03-indice-custo-governo
python codigo/rodar_tudo.py     # baixa a planilha do Dataverse e roda os passos 1 a 4 (alguns segundos)
```

| Script | O que faz |
|---|---|
| `00_coleta_portal.py` | (opcional) baixa de novo o gasto mensal por órgão do Portal; o Portal às vezes pede verificação humana no navegador |
| `00_emendas_camara.py` | (opcional) baixa as bases Access de execução da Câmara (2002-2017) e calcula as emendas individuais por ano; precisa do `mdbtools` |
| `00_emendas_gold.py` | (opcional) agrega do gold a RP-6 paga por mês e o pago por RP por ano (precisa de `GCS_SA_KEY_JSON` ou `GOLD_DIR`) |
| `01_dados_autores.py` | baixa o pacote do Dataverse, extrai os componentes e mostra os problemas da planilha |
| `02_replica_rap.py` | refaz o ICG de 1995-2013 e compara com a RAP e com a série de 2022 |
| `03_componentes_publicos.py` | trata os problemas e emenda os componentes dos autores com os dados públicos, de 1995 a nov/2026 |
| `04_serie_estendida.py` | calcula as quatro versões de 2007 a 2026; tabelas e figuras |
| `05_replica_corrigida.py` | conserta as emendas de 1999-2005 com a fonte externa e refaz a réplica de 1995-2013 |

## Limites

- A contagem de ministérios depois de set/2017 segue a contagem usual, que pode diferir da dos autores em uma ou duas pastas.
- Os gabinetes do Ipea vão até abril de 2024; depois disso a composição partidária de Lula 3 é mantida igual (16 pastas de aliados).
- O gasto de 2014 em diante é outra fonte (Portal), ajustada ao nível da planilha por uma razão constante; mês a mês as duas fontes correlacionam pouco.
- 2020 tem o gasto da pandemia (gasto sem Previdência a 18% do PIB, contra 11-12% nos outros anos): o pico de 2020 nas versões ajustadas é em parte isso.
- As emendas discricionárias são anuais divididas por 12 (o gold não data os pagamentos de RP-8 e RP-9) e faltam em 2014-2016; nesses anos a versão de coalizão usa só ministérios e gasto.
- As emendas de 2016-2017 do gold só incluem emendas de 2015 em diante (restos a pagar mais antigos ficam de fora).
- O ICG descreve; não identifica efeito da regra das emendas (ver o METODOS.md da pasta 02).

## Status

Réplica concluída, com e sem o conserto das emendas; reconstrução 2007-2026 concluída com as limitações acima. Falta fonte para as emendas de 1995-1996.
