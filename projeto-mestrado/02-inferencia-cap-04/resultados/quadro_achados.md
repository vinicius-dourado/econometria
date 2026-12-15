# O que sobrevive à inferência

Gerado por `codigo/07_relatar.py`. Hipóteses: A (governo mais fraco), B (com quem negocia), C (outras moedas), D (líderes). 'Sobrevive' = rejeita b = 0 a 5% com o erro-padrão adequado; não quer dizer causal.

| Hipótese | Achado (pasta 01) | Estimativa | Erro-padrão | Valor-p | Erro-padrão usado | Veredito |
|---|---|---|---|---|---|---|
| A | Apoio, com a base constante, maior depois de 2015 (pos_ec86) | 0,0122 | 0,0056 | 0,030 | agrupado (deputado) | frágil: some com o corte em 2014 (LDO 2014, exp. 9); não é causal |
| A/B | Quem recebe mais da cota no ano vota mais com o governo (frac_paga) | 0,196 | 0,031 | < 0,001 | agrupado (deputado) | sobrevive (associação) |
| A | O elo frac_paga → apoio é o mesmo nos 3 governos? (F, q = 2) |  |  | 0,004 | agrupado (deputado) | rejeita: o Temer é mais fraco |
| A | Lula 3 - Bolsonaro no elo frac_paga → apoio | -0,138 | 0,106 | 0,195 | agrupado (deputado) | não se distinguem |
| B | Lula 3: quem vota com o governo recebe antes (dias, apoio 0 → 1) | -89,5 | 8,1 | < 0,001 | agrupado (deputado) | sobrevive, inclusive dentro do partido |
| B | Lula 3 - Bolsonaro nesse elo (dias) | -66,9 | 13,4 | < 0,001 | agrupado (deputado) | sobrevive: mais forte no Lula 3 |
| B | Bolsonaro: o mesmo elo, dentro do partido | 1,6 | 23,4 | 0,945 | agrupado (deputado) | some: a fila era por partido |
| D | Líder apoia mais emenda de comissão (probabilidade) | 0,126 | 0,049 | 0,010 | agrupado (deputado) | sobrevive |
| D | Líder - presidente de comissão nessa probabilidade | 0,051 | 0,057 | 0,366 | agrupado (deputado) | não se distinguem |
| C/D | Líder pediu mais RP-8 da saúde em 2025 (R$ mi) | 34,1 | 12,9 | 0,008 | HC1 | sobrevive, mas impreciso (IC95 de R$ 9 a 59 mi) |
| A/B | Deputado × votação: R$ 1 mi pago nos 30 dias antes → seguiu o governo | -0,00021 | 0,00073 | 0,770 | agrupado (deputado e votação) | nada |
| A/B | Placebo: R$ 1 mi pago nos 30 dias depois | -0,00074 | 0,00066 | 0,263 | agrupado (deputado e votação) | nada (como deve ser) |
| A/B | Lula 3: R$ mi pagos por dia a mais na semana antes de votação-chave | 60,3 | 41,4 | 0,145 | Newey-West (14 dias) | não sobrevive sozinho |
| A/B | Lula 3: semana antes - semana depois (R$ mi por dia) | 90,2 | 41,4 | 0,029 | Newey-West (14 dias) | fraco (indício) |
| C | Apoio médio anual × fatia discricionária (n = 12 anos) | -0,086 | 0,075 | 0,252 | Newey-West (1 ano) | sem informação |
