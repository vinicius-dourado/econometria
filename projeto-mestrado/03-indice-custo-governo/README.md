# Projeto de mestrado: o Índice de Custo de Governo (ICG), refeito e estendido até 2026

Reconstrução do **Índice de Custo de Governo** de Bertholini e Pereira (2017), que mede quanto o presidente "gasta" para manter a coalizão: número de ministérios, gasto dos ministérios e emendas individuais executadas. O artigo cobre janeiro de 1995 a dezembro de 2013. Aqui o índice é (1) refeito com os dados dos próprios autores, (2) conferido contra o que foi publicado, (3) estendido até novembro de 2026 com dados públicos e (4) calculado também **sem as emendas**, porque desde a LDO 2014 a execução das emendas individuais é obrigatória e o volume pago deixou de ser escolha do governo.

- [GUIA.md](GUIA.md): o guia didático. Explica cada passo (padronização, logaritmo, componentes principais, escala 0-100, média móvel, deflação, emenda de séries) com os números daqui, e lê cada resultado.
- [`resultados/icg_mensal.csv`](resultados/icg_mensal.csv): a série mensal pronta para usar, com os componentes, a fonte de cada um e as versões do índice.
- [`resultados/icg_medias_mandato.md`](resultados/icg_medias_mandato.md): médias por mandato, de FHC 1 a Lula 3.
- [`resultados/replica_medias_mandato.md`](resultados/replica_medias_mandato.md): a réplica de 1995-2013 contra o publicado.

## Referências

- Bertholini, F.; Pereira, C. (2017). Pagando o preço de governar: custos de gerência de coalizão no presidencialismo brasileiro. *Revista de Administração Pública*, 51(4), 528-550. [doi:10.1590/0034-7612154969](https://doi.org/10.1590/0034-7612154969)
- Pereira, C.; Bertholini, F.; Melo, M. (2023). "Congruent we govern": cost of governance in multiparty presidentialism. *Government and Opposition*, 58(4), 843-861 (on-line em 2022). [doi:10.1017/gov.2022.15](https://doi.org/10.1017/gov.2022.15). Pacote de replicação: [doi:10.7910/DVN/IEK5UG](https://doi.org/10.7910/DVN/IEK5UG) (Harvard Dataverse, CC0), com a planilha mensal 1988-2017 (`dataset_coalmngm_brazil_v8.xlsx`) e os escores do ICG 1995-2016 (`ICG_scores.rds`).

O artigo da RAP não tem pacote próprio; a planilha do Dataverse é a base que os autores mantêm desde então (o dicionário dela diz "versão de 2013-07", atualizada até 2017).

## Dados

| Componente | 1995-2013 | Depois | Observação |
|---|---|---|---|
| Ministérios | planilha dos autores (`cabinet_size`) | planilha até set/2017; depois [`insumos/ministerios_linha_do_tempo.csv`](insumos/ministerios_linha_do_tempo.csv) | contagem usual de pastas com status de ministério; cada mudança com a norma |
| Gasto ministerial | planilha (`tot_expen`, despesa liquidada, R$ de 2014) | [Portal da Transparência](https://portaldatransparencia.gov.br/despesas/orgao), despesa liquidada por órgão superior, menos a Fazenda, jan/2014 a nov/2026 ([`insumos/portal_despesa_orgao_mensal.csv`](insumos/portal_despesa_orgao_mensal.csv)) | deflacionado pelo IPCA (série 433 do BCB, [`insumos/ipca_mensal_bcb433.csv`](insumos/ipca_mensal_bcb433.csv)) e ajustado ao nível da planilha pela razão média de jan/2014 a set/2015 (1,214) |
| Emendas individuais | planilha (`tot_amen`), **sem 1995-1996 e 1999-2005** | planilha até dez/2015; depois o pagamento da RP-6 por mês no gold do `emendas-parlamentares` ([`insumos/emendas_rp6_pagas_mensal.csv`](insumos/emendas_rp6_pagas_mensal.csv)) | 1999-2005 tem erro de unidade na planilha (ver abaixo) |

A planilha e os escores dos autores são baixados do Dataverse para `dados/` (fora do Git) pelo passo 1. Os insumos públicos são pequenos e estão versionados.

## Problemas achados nos dados dos autores

1. **Emendas de 1999-2005 com unidade errada.** Em 1999-2001 a soma anual passa de R$ 1 trilhão (mais que o orçamento federal inteiro); em 2002-2005, uns R$ 35 bi por ano, contra R$ 1-2 bi antes e depois. Com esses dados, a carga das emendas no componente principal sai **negativa** (-0,46), não +0,497 como na RAP.
2. **Emendas não existem em 1995-1996** na planilha, embora o artigo diga que o índice começa em 1995.
3. **A Previdência some do gasto entre out/2015 e 2016** (fusão com o Trabalho, depois mudança para a Fazenda e o MDS): o gasto mensal médio cai de R$ 90 bi para R$ 47 bi. Parte da queda do ICG de Dilma 2 e de Temer na série dos autores (Temer = 15,4 em 2022) vem desse buraco. A extensão daqui usa o Portal a partir de 2014, que reclassifica tudo pela estrutura atual de órgãos e não tem o buraco.

## Resultados

**Réplica (1995-2013).** Com os dados dos autores e os pesos publicados na RAP, as médias por mandato ficam em 15,2 (FHC 1), 48,5 (FHC 2), 59,5 (Lula 1), 67,7 (Lula 2) e 76,0 (Dilma 1), contra 14,1; 37,2; 63,3; 69,1 e 76,0 no artigo. A ordem dos mandatos é a mesma; FHC 2 sobra 11 pontos, exatamente nos anos das emendas infladas. A variância explicada pelo componente principal é 68,4% (RAP: 70,8%) e os tamanhos das cargas batem (0,65; 0,60; 0,46 contra 0,62; 0,61; 0,50).

**Série estendida** (régua de 1995-2013: 0 e 100 = mês mais barato e mais caro do período do artigo, antes da suavização; suavizado, 1995-2013 vai de 11,5 a 78,6):

| Mandato | ICG completo | ICG sem emendas |
|---|---|---|
| FHC 1 | 16,2 | 14,7 |
| FHC 2 | 31,6 | 30,2 |
| Lula 1 | 50,1 | 52,2 |
| Lula 2 | 66,3 | 68,7 |
| Dilma 1 | 74,9 | 78,0 |
| Dilma 2 (até abr/2016) | 66,6 | 75,9 |
| Temer | 64,4 | 61,3 |
| Bolsonaro | 56,8 | 51,3 |
| Lula 3 (até nov/2026) | 94,6 | 84,8 |

Lula 3 é o mandato mais caro da série nas duas versões e em todas as variantes de robustez (pesos da RAP, gasto sem Previdência, régua 1995-2026). Bolsonaro fica abaixo de todos os mandatos desde Lula 2. Tirar as emendas reduz Lula 3 em uns 10 pontos, porque a cota individual dobrou em 2023 (EC 126/2022).

![ICG estendido](resultados/fig2_icg_estendido.png)

## Como rodar

```bash
pip install -r requirements.txt
cd projeto-mestrado/03-indice-custo-governo
python codigo/rodar_tudo.py     # baixa a planilha do Dataverse e roda os passos 1 a 4 (alguns segundos)
```

| Script | O que faz |
|---|---|
| `00_coleta_portal.py` | (opcional) baixa de novo o gasto mensal por órgão do Portal; o Portal às vezes pede verificação humana no navegador |
| `00_emendas_gold.py` | (opcional) agrega o pagamento mensal da RP-6 do gold (precisa de `GCS_SA_KEY_JSON` ou `GOLD_DIR`) |
| `01_dados_autores.py` | baixa o pacote do Dataverse, extrai os componentes e mostra os três problemas da planilha |
| `02_replica_rap.py` | refaz o ICG de 1995-2013 e compara com a RAP e com a série de 2022 |
| `03_componentes_publicos.py` | emenda os componentes dos autores com os dados públicos, de 1995 a nov/2026 |
| `04_serie_estendida.py` | calcula o ICG completo, sem emendas e as variantes de robustez; tabelas e figuras |

## Limites

- Não é a série exata da RAP: os autores não publicaram os dados da versão de 2017, e a planilha disponível tem os erros acima. A réplica bate na ordem e em três de cinco médias.
- A contagem de ministérios depois de set/2017 segue a contagem usual (imprensa e governo), que pode diferir da dos autores em uma ou duas pastas (a planilha dava 30 em 2017; a contagem usual, 28).
- O gasto de 2014 em diante é outra fonte (Portal), ajustada ao nível da planilha por uma razão constante. Mês a mês as duas fontes correlacionam pouco (0,39 no log); no ano andam juntas.
- As emendas de 2016-2017 do gold só incluem as emendas de 2015 em diante (restos a pagar de emendas antigas ficam de fora). Cada parte paga conta no mês do primeiro pagamento.
- O gasto tem tendência própria (Previdência e saúde crescem todo ano), e 2020 tem o auxílio emergencial. Os autores, em 2022, passaram a corrigir pelo PIB; aqui isso fica como robustez (gasto sem Previdência; régua 1995-2026).
- A divisão do custo entre o partido do presidente e os aliados (a outra metade do artigo) não foi refeita: exige o partido de cada ministro mês a mês depois de 2017 (há gabinetes no `chamberofdeputiesBrazil`).

## Status

Réplica e extensão concluídas, com as limitações acima. Exploratório: o ICG é descritivo e não identifica efeito da regra das emendas (ver o METODOS.md da pasta 02).
