# Projeto de mestrado: primeiros experimentos (Wooldridge, caps. 2 e 3)

Primeira aplicação da trilha do Wooldridge à pergunta do mestrado: **a impositividade e a cota fixa das emendas parlamentares afetaram a gestão de coalizão do governo?** Quatro hipóteses: (A) governo mais fraco nas votações; (B) mudou com quem o governo negocia; (C) outras moedas ganharam peso; (D) maior dependência de líderes.

O guia didático, com a leitura de cada número, está em [GUIA.md](GUIA.md).

## Dados

| Fonte | Onde | Uso |
|---|---|---|
| Votações nominais da Câmara, legislaturas 53 a 57 (2007-2026), com orientação do governo | `chamberofdeputiesBrazil`: `dados/legNN/` e `analises/comum/p1.py` | apoio ao governo por deputado e ano |
| Gabinetes e índice de proporcionalidade (Ipea, estendido) | `chamberofdeputiesBrazil`: `dados/gabinetes/` | partido na base; moeda "pastas" |
| Líderes e presidentes de comissão | `chamberofdeputiesBrazil`: `dados/legNN/lideres.parquet`, `deputados_orgaos.parquet` | cargos |
| Emendas de todas as RPs com autorizado, empenhado e pago (SIGA Brasil) | gold do `emendas-parlamentares`: `emendas/dim_emenda` | cota, fração empenhada e paga; série por RP |
| Ligação autor da emenda → deputado | gold: `emendas/ponte_autor_ano` | 81,0% do empenhado RP-6 (o resto é de senadores) |
| Apoiadores de emendas de relator (RP-9) e de comissão (RP-8) | gold: `emendas/ponte_emenda_apoiador` | quem entra nas moedas discricionárias |
| Cada parte de cada emenda com a **data do pagamento** (ordem bancária, depósito do FNS, desembolso do convênio) | gold: `emendas/fato_parte` | pagamentos por deputado e por dia (`dados/pagamentos_rp6_dia.parquet`); calendário da cota |
| Pedidos de emendas de comissão da saúde por parlamentar (FNS, 2025-2026) | gold: `emendas/ponte_emenda_solicitante_saude` | a moeda de comissão em reais |

O `chamberofdeputiesBrazil` precisa estar clonado ao lado deste repositório (ou em `CHAMBER_DIR`). O gold fica no bucket privado `gs://dados-emendas-parlamentares/data/gold`; os scripts o leem com a conta de serviço só de leitura da variável `GCS_SA_KEY_JSON` (ou de uma cópia local em `GOLD_DIR`) e guardam as tabelas em `dados/gold/`, fora do Git. Para baixar de novo depois de o pipeline atualizar o gold, rode com `GOLD_ATUALIZAR=1`. As bases derivadas (`dados/painel_deputado_ano.parquet`, `dados/pagamentos_rp6_dia.parquet`) também não vão para o Git. Esta versão usa o gold de 14/12/2026.

**Limitações conhecidas:** só a cota individual (RP-6) tem data de pagamento; RP-8 e RP-9 ficam só com o valor anual; parte paga em várias vezes entra na data do 1º pagamento (7% do valor); a lista de apoiadores do RP-9 é incompleta e sem valor; não há emendas antes de 2015; RP-7 de 2015-2016 e RP-8 antes de 2020 aparecem zerados no gold.

## Experimentos

| Script | Hipótese | Método (capítulo) |
|---|---|---|
| `00_montar_painel.py` | — | painel deputado × ano e pagamentos por deputado × dia |
| `01_apoio_antes_depois.py` | A | regressão simples com dummy, múltipla, fórmula do viés de variável omitida (2, 3) |
| `02_emendas_e_apoio.py` | A, B, C | variância de x, múltipla, viés de variável omitida, parcialização (Frisch-Waugh-Lovell), x binário (2, 3) |
| `03_quem_recebe.py` | B, D | múltipla por governo, coeficiente de variação, y binário (probabilidade linear) (3, prévia do 7) |
| `04_outras_moedas.py` | C | série por RP (com RP-9) e regressões com n = 12 e 20 (2) |
| `05_quando_paga.py` | A, B, D | calendário da cota, vedação eleitoral, quem recebe primeiro, viés com duas omitidas, dummies de partido (3) |
| `06_pagamento_e_voto.py` | A, C, D | série diária com dummies de mês, deputado × votação com dummies de votação e de deputado pelo atalho de FWL, placebo (3, prévia do 13-14) |

```bash
pip install -r requirements.txt
cd projeto-mestrado/01-experimentos-caps-02-03
python codigo/rodar_tudo.py
```

## Status

Exploratório. Sem inferência estatística (cap. 4) e sem desenho causal: são descrições condicionais que orientam os próximos passos. A inferência desses resultados (o que sobrevive ao acaso) e o desenho de pesquisa revisto estão em [`02-inferencia-cap-04`](../02-inferencia-cap-04). Nenhum resultado aqui substitui os pré-registros do `chamberofdeputiesBrazil`.
