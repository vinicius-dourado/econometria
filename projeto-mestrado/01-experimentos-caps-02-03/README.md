# Projeto de mestrado: primeiros experimentos (Wooldridge, caps. 2 e 3)

Primeira aplicação da trilha do Wooldridge à pergunta do mestrado: **a impositividade e a cota fixa das emendas parlamentares afetaram a gestão de coalizão do governo?** Quatro hipóteses: (A) governo mais fraco nas votações; (B) mudou com quem o governo negocia; (C) outras moedas ganharam peso; (D) maior dependência de líderes.

O guia didático, com a leitura de cada número, está em [GUIA.md](GUIA.md).

## Dados

Todos vêm do repositório `chamberofdeputiesBrazil`, que precisa estar clonado ao lado deste (ou em `CHAMBER_DIR`):

| Fonte | Caminho no chamberofdeputiesBrazil | Uso |
|---|---|---|
| Votações nominais da Câmara, legislaturas 53 a 57 (2007-2026), com orientação do governo | `dados/legNN/` e `analises/comum/p1.py` | apoio ao governo por deputado e ano |
| Gabinetes e índice de proporcionalidade (Ipea, estendido) | `dados/gabinetes/` | partido na base; moeda "pastas" |
| Líderes e presidentes de comissão | `dados/legNN/lideres.parquet`, `deputados_orgaos.parquet` | cargos |
| Empenhos de emendas com detalhe (Portal da Transparência, 2015-2026) | `dados/emendas/bronze/portal_transparencia_detalhe_empenho/` | emendas individuais e de bancada por autor |
| Emendas de comissão (RP-8, SIGA Brasil) | `dados/emendas/emendas_rp8_por_autor.xlsx` | moeda RP-8 |

O painel derivado (`dados/painel_deputado_ano.parquet`) é gerado pelo `codigo/00_montar_painel.py` e não vai para o Git.

**Limitações conhecidas:** o detalhe dos empenhos está incompleto (carga parcial; 20 a 30% do empenhado RP-6/RP-7 fora, segundo o `emendas-parlamentares`); não há data de pagamento; o RP-9 não está em nenhuma base; não há emendas antes de 2015. A ligação autor da emenda → deputado é por nome e cobre 79,9% do valor individual.

## Experimentos

| Script | Hipótese | Método (capítulo) |
|---|---|---|
| `00_montar_painel.py` | — | painel deputado × ano |
| `01_apoio_antes_depois.py` | A | regressão simples com dummy, múltipla, fórmula do viés de variável omitida (2, 3) |
| `02_emendas_e_apoio.py` | A, B | nível e nível-log, múltipla, parcialização (Frisch-Waugh-Lovell) (2, 3) |
| `03_quem_recebe.py` | B, D | múltipla por período, coeficiente de variação, R² (3) |
| `04_outras_moedas.py` | C | série descritiva e regressão com n = 20 (2) |

```bash
pip install -r requirements.txt duckdb openpyxl
cd projeto-mestrado/01-experimentos-caps-02-03
python codigo/rodar_tudo.py
```

## Status

Exploratório. Sem inferência estatística (cap. 4) e sem desenho causal: são descrições condicionais que orientam os próximos passos. Nenhum resultado aqui substitui os pré-registros do `chamberofdeputiesBrazil`.
