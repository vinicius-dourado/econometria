# Projeto de mestrado: inferência (Wooldridge, cap. 4)

Segunda aplicação da trilha do Wooldridge à pergunta do mestrado: **a impositividade e a cota fixa das emendas parlamentares afetaram a gestão de coalizão do governo?** Quatro hipóteses: (A) governo mais fraco nas votações; (B) mudou com quem o governo negocia; (C) outras moedas ganharam peso; (D) maior dependência de líderes.

A pasta 01 ([`01-experimentos-caps-02-03`](../01-experimentos-caps-02-03)) estimou as relações sem inferência. Esta pasta pergunta **quais delas são maiores que o acaso**, ensinando o cap. 4 com esses mesmos modelos, e vai além do capítulo para corrigir o erro-padrão (agrupado, HC1, Newey-West), que nos nossos dados é pequeno demais.

- [GUIA.md](GUIA.md): o guia didático do cap. 4 (teste t, intervalos de confiança, combinações lineares, teste F, relato), com a leitura de cada número, exercícios e glossário.
- [DESENHO.md](DESENHO.md): o desenho de pesquisa revisto com o que os dados mostraram até aqui (nova formulação da pergunta, quatro desenhos, plano de inferência, dados a construir).
- [METODOS.md](METODOS.md): a data correta da regra (2014, pela LDO) e, para cada método clássico e cada comparação entre governos (Dilma 2 × Temer, ciclos, Bolsonaro, Lula 3), que portas os dados abrem ou fecham, com os riscos de seleção e heterogeneidade.
- [`resultados/quadro_achados.md`](resultados/quadro_achados.md): cada achado da pasta 01 com o erro-padrão adequado e o veredito.

## Dados

Os mesmos da pasta 01: votações, gabinetes e cargos do `chamberofdeputiesBrazil` (clonado ao lado, ou em `CHAMBER_DIR`) e o gold do `emendas-parlamentares` (bucket privado `gs://dados-emendas-parlamentares/data/gold`, lido com a conta de serviço só de leitura de `GCS_SA_KEY_JSON`, ou de uma cópia em `GOLD_DIR`). Os scripts desta pasta reusam o `comum.py` e as bases derivadas da pasta 01 (`../01-experimentos-caps-02-03/dados/`, fora do Git). Versão do gold: 14/12/2026 (conferida em 15/12: a mesma do PR #9, já com o TransfereGov corrigido).

## Experimentos

| Script | Seção do livro | O que faz |
|---|---|---|
| `01_distribuicao_amostral.py` | 4.1 | RLM.6 nos resíduos; distribuição de b̂ sob H0 por permutação |
| `02_teste_t.py` | 4.2 | teste bilateral passo a passo, unilateral, contra outro valor, significância estatística × econômica |
| `03_intervalos.py` | 4.3 | IC passo a passo, nível de confiança, "não significativo", ICs por governo |
| `04_combinacao_linear.py` | 4.4 | líder × presidente de comissão, Lula 3 × Bolsonaro (interações), pago antes × depois do voto |
| `05_teste_F.py` | 4.5 | exclusão dos cargos (SQR e R²), dummies de ano e de partido, inclinações iguais entre governos, significância geral, F = t² |
| `06_erros_padrao_realistas.py` | prévia de 8, 12, 13-14 | HC1, agrupado por deputado, por votação e nos dois sentidos, Newey-West |
| `07_relatar.py` | 4.6 | tabelas no formato do livro e quadro do que sobrevive |
| `08_viabilidade_desenho.py` | — | números de viabilidade do DESENHO.md (vedação × STF em 2024, metades da fila do Pix, municípios com vários autores, número de grupos) |
| `09_portas_dos_desenhos.py` | — | números do METODOS.md (corte da regra em 2014 × 2015, diferenças em diferenças entre ciclos com placebos, Dilma 2 × Temer) |

```bash
pip install -r requirements.txt
cd projeto-mestrado/02-inferencia-cap-04
python codigo/rodar_tudo.py
```

## Status

Exploratório. A inferência mostra o que é maior que o acaso amostral, não o que é causal; a identificação é o assunto do DESENHO.md. Nenhum resultado aqui substitui os pré-registros do `chamberofdeputiesBrazil`.
