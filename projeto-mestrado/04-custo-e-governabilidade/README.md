# 04 · Custo de governo e governabilidade

**Pergunta:** quando o governo "paga" mais para manter a coalizão (mais ministérios, mais gasto nas pastas, mais emendas), os deputados da base votam mais com ele?

Juntamos o **Índice de Custo de Governo (ICG)** reconstruído na [pasta 03](../03-indice-custo-governo) (mensal, jan/2007 a nov/2026) com os **votos nominais de Plenário** do [`chamberofdeputiesBrazil`](https://github.com/vinicius-dourado/chamberofdeputiesBrazil) (fev/2007 a out/2026). A medida de governabilidade é a **taxa de apoio**: a porcentagem das votações do mês em que o deputado votou como o governo orientou. A **base** são os deputados cujo partido tinha ministério (gabinetes do Ipea).

- [GUIA.md](GUIA.md): o guia didático. Explica por que a correlação simples no tempo engana, o que fazem os efeitos fixos, por que o erro-padrão tem de ser agrupado por mês, como ler cada coeficiente, e o que fica de pé.
- [`resultados/saida_completa.txt`](resultados/saida_completa.txt): a saída de todos os scripts, com a leitura de cada número logo abaixo dele.

## Resultado em uma frase

**Entre governos**, os mais caros tiveram a base **menos** fiel (correlação de −0,63 entre as seis médias). **Dentro de um mesmo governo**, comparando cada deputado com ele mesmo, um mês mais caro **não** vem com a base votando mais com o governo: o coeficiente é −1,5 p.p. por desvio-padrão do ICG, com intervalo de 95% de −3,9 a +0,9. Isso descarta um efeito positivo maior que ~1 p.p. O padrão combina melhor com "custo alto é sintoma de base difícil" do que com "custo compra apoio", mas os dados não separam as duas direções.

## Principais números

Painel deputado × mês da base: 34.184 deputado-meses, 1.319 deputados, 156 meses; apoio médio de 87,7%. Coeficientes em pontos percentuais (p.p.) de apoio para 1 desvio-padrão (DP) a mais do índice ou do componente; efeito fixo de deputado × governo, mês do ano e ano de eleição; erros-padrão agrupados por deputado e por mês.

| O que entra | Coeficiente | IC 95% | Leitura |
|---|---|---|---|
| ICG ajustado | −1,52 | −3,9 a 0,9 | nada distinguível de zero; descarta efeito positivo > 0,9 p.p. |
| ICG ajustado sem emendas | −1,16 | −4,1 a 1,8 | idem |
| ICG de coalizão (ministérios de aliados + emendas discricionárias) | 0,01 | −2,2 a 2,2 | zero, com intervalo estreito |
| ICG ajustado **com** a média móvel da pasta 03 | −4,63 | −7,6 a −1,7 | "significativo", mas é artefato: a média móvel centrada põe meses futuros no mês de hoje |
| Nº de ministérios | −13,3 (−2,2 por pasta) | −20,7 a −6,0 | vem de 12 reformas ministeriais; com tendência por governo cai para −6,9 (IC −16,7 a 3,0) |
| Ministérios de aliados | 0,1 | −4,1 a 4,3 | zero |
| Gasto sem Previdência (% PIB, log) | 0,2 | −1,8 a 2,2 | zero |
| Emendas individuais pagas (log) | −0,7 | −2,2 a 0,8 | zero |
| Emendas discricionárias, RP-7/8/9 (log) | 0,6 | −1,6 a 2,8 | zero |

**Empenho, pagamento e andamento (passo 5, 2016-2026).** Medindo as emendas individuais pelo **empenho**, pelo **pagamento** ou pelo **andamento** (empenho ou pagamento no período), sem trocar uma pela outra: no painel mensal, nada (empenho +0,6; pagamento −0,7; andamento 0,0 p.p. por DP). No tempo de cada votação (deputado × votação, o que andou no país 30 dias antes e 30 dias depois), nem compra nem prêmio. Só nas 120 votações apertadas o "depois" sai negativo nas três medidas (andamento −5,4 p.p., p < 0,001, robusto a tirar qualquer governo): depois de votações apertadas em que a base falhou, mais emendas andaram. É reação do governo, não prêmio.

Outros resultados (passo 4): o custo **do mês anterior** sai negativo (−2,9 p.p.), mas um placebo (o custo de 6 meses **depois**) também sai negativo (−2,4), sinal de que o que liga os dois é o calendário de cada mandato; com tendência por governo, ambos somem. Depois de meses de apoio fraco, o ICG tende a **subir** nos 3 meses seguintes (indício fraco, p ≈ 0,11). Comparar base e oposição no mesmo mês (para tirar a agenda) dá um "efeito" positivo que desaparece quando cada governo tem sua própria distância média.

## Como rodar

```bash
# chamberofdeputiesBrazil clonado ao lado do econometria (ou CHAMBER_DIR=/caminho)
cd projeto-mestrado/04-custo-e-governabilidade
python codigo/rodar_tudo.py
```

| Script | O que faz |
|---|---|
| `00_montar_painel.py` | Painel deputado × mês (apoio, apoio nas votações divergentes, base) e custo mensal (componentes em log e ICG sem média móvel). Usa `p1.carregar_cache` do chamberofdeputiesBrazil. |
| `01_series_no_tempo.py` | Comparação entre governos e a série agregada: as armadilhas de tendência, média móvel e autocorrelação. |
| `02_painel_efeitos_fixos.py` | Resultado principal: a escada de especificações, os cinco erros-padrão, as versões do índice e a robustez. |
| `03_componentes.py` | Cada componente sozinho e todos juntos, com e sem tendência por governo; as reformas ministeriais. |
| `04_direcao_e_comparacoes.py` | Defasagens e placebos, o custo reagindo ao apoio, base × oposição no mesmo mês. |
| `05_empenho_pagamento_andamento.py` | Emendas RP-6 pelo empenho, pelo pagamento e pelo andamento (gold do emendas-parlamentares, pela data de cada evento), no painel mensal e em janelas de 30 dias antes e depois de cada votação. Precisa de `GCS_SA_KEY_JSON`. |

## Escolhas e limites

- **Votações:** Plenário, voto Sim/Não/Obstrução (obstrução = não), orientação do governo oficial ou da bancada do Governo (fontes 1 e 2 do `p1.py`), a mesma convenção das pastas 01 e 02. Deputado-mês entra com pelo menos 5 votações.
- **Base:** partido com ministério em mais da metade das votações do mês (gabinetes do Ipea, convenção do `chamberofdeputiesBrazil`). Por essa régua, Bolsonaro tem pouca base até 2021 (ministros sem partido); 2020-2021 quase some da série agregada. Definir a base pela própria votação (coalizão legislativa) seria circular aqui, porque a votação é o resultado.
- **ICG mês a mês:** recalculado sem a média móvel 2×12 da pasta 03, com os mesmos componentes e pesos da RAP. A versão suavizada aparece só para mostrar o problema.
- **Empenho e liquidação:** a data do empenho vem das notas de empenho do gold (`fato_parte.dt_reserva`), completa de 2016 em diante. A liquidação não tem data no gold.
- **Emendas discricionárias:** anuais divididas por 12 e faltantes em 2014-2016 (ver pasta 03). Não variam dentro do ano; o coeficiente delas vem da variação entre anos de um mesmo governo.
- **O que isto não é:** um efeito causal. O custo é escolhido pelo governo, muitas vezes em reação à própria base. Os efeitos fixos tiram o que é fixo no deputado e no governo; não tiram o que muda junto no tempo (crise, agenda, popularidade do presidente). Ver o GUIA, seção 9.
