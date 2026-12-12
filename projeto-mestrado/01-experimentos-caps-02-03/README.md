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

O `chamberofdeputiesBrazil` precisa estar clonado ao lado deste repositório (ou em `CHAMBER_DIR`). O gold fica no bucket privado `gs://dados-emendas-parlamentares/data/gold`; os scripts o leem com a conta de serviço só de leitura da variável `GCS_SA_KEY_JSON` (ou de uma cópia local em `GOLD_DIR`) e guardam as tabelas em `dados/gold/`, fora do Git. O painel derivado (`dados/painel_deputado_ano.parquet`) também não vai para o Git.

**Limitações conhecidas:** a execução das emendas é anual (fração paga no exercício), sem a data de cada pagamento; a lista de apoiadores do RP-9 é incompleta e sem valor; não há emendas antes de 2015; RP-7 de 2015-2016 e RP-8 antes de 2020 aparecem zerados no gold.

## Experimentos

| Script | Hipótese | Método (capítulo) |
|---|---|---|
| `00_montar_painel.py` | — | painel deputado × ano |
| `01_apoio_antes_depois.py` | A | regressão simples com dummy, múltipla, fórmula do viés de variável omitida (2, 3) |
| `02_emendas_e_apoio.py` | A, B, C | variância de x, múltipla, viés de variável omitida, parcialização (Frisch-Waugh-Lovell), x binário (2, 3) |
| `03_quem_recebe.py` | B, D | múltipla por governo, coeficiente de variação, y binário (probabilidade linear) (3, prévia do 7) |
| `04_outras_moedas.py` | C | série por RP (com RP-9) e regressões com n = 12 e 20 (2) |

```bash
pip install -r requirements.txt
cd projeto-mestrado/01-experimentos-caps-02-03
python codigo/rodar_tudo.py
```

## Status

Exploratório. Sem inferência estatística (cap. 4) e sem desenho causal: são descrições condicionais que orientam os próximos passos. Nenhum resultado aqui substitui os pré-registros do `chamberofdeputiesBrazil`.
