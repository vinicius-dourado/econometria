# 05. Emendas singulares: réplica de Graton, Bonacim e Sakurai (2020) e o antes e depois da impositividade

**Artigo:** Graton, L. H. T., Bonacim, C. A. G., & Sakurai, S. N. (2020). [Práticas de barganha política por meio da execução orçamentária federal](https://www.scielo.br/j/rap/a/vRW5qtKKttnHVg3f3M485wz/). *Revista de Administração Pública*, 54(5), 1361-1381.

**Pergunta:** o governo executa mais as emendas de quem vota com ele? E isso mudou quando a execução virou obrigatória, em 2014?

**Para aprender com este exemplo:** o [GUIA](GUIA.md) explica cada passo e cada número para quem está começando.

**Próximo passo:** o [DESENHO_CAUSAL](DESENHO_CAUSAL.md) propõe como testar se a regra causou a mudança e se a barganha acabou. O foco escolhido é a barganha: ver [MOEDAS](MOEDAS.md). O desenho causal com etapa qualitativa está em [DESENHO_MISTO](DESENHO_MISTO.md).

## O que encontramos

1. **A réplica funciona no essencial.** Com dados públicos, chegamos ao mesmo total de emendas do artigo (diferença de até 1,4% nas quatro legislaturas comparáveis; o artigo pediu os dados à SOF) e a coeficientes parecidos.
2. **Um resultado do artigo não se repete.** O artigo diz que deputados da coligação recebem menos. Aqui o coeficiente é positivo e não se distingue de zero.
3. **O "liquidado" tem uma armadilha.** Até 2014, nestas bases, ele é igual ao empenhado. De 2015 em diante, é 2% a 19% do empenhado. Comparar o liquidado antes e depois da regra mediria a mudança de registro, e não a execução. Por isso o antes e depois usa empenhado e pago.
4. **O prêmio político no empenho quase desaparece depois de 2014.** Até 2013, partidos da coligação tinham 11,8 pontos percentuais (p.p.) a mais de empenho; depois, −1,1. É uma comparação no tempo, e não uma prova de causa.

| y = ln(valor liquidado) | Artigo, 2000-2017 | Nossa réplica, 2002-2017 |
|---|---|---|
| Votos com o governo no ano anterior | 0,268 (p = 0,088) | 0,175 (p = 0,079) |
| Partido de esquerda | 0,203 (p < 0,001) | 0,155 (p < 0,001) |
| Partido da coligação | −0,160 (p < 0,001) | 0,076 (p = 0,485) |
| Proporção de emendas para municípios | 0,538 (p < 0,001) | 0,652 (p < 0,001) |
| Razão inversa de Mills | −0,538 (p < 0,001) | −0,977 (p < 0,001) |
| Observações (deputado e ano) | 2.718 | 5.306 |

![Prêmio político no empenho](resultados/fig2_premio.png)

## Tabelas

| Arquivo em `resultados/` | Conteúdo |
|---|---|
| [`tab2_probit.md`](resultados/tab2_probit.md) | 1º estágio, por legislatura, ao lado do artigo |
| [`tab3_principal.md`](resultados/tab3_principal.md) | 2º estágio, ao lado do artigo, com cinco variações |
| [`tab4_sem_correcao.md`](resultados/tab4_sem_correcao.md) | modelo sem correção de seleção |
| [`tab5_antes_depois.md`](resultados/tab5_antes_depois.md) | execução antes e depois de 2014, por ano e em painel |
| [`tab6_selecao.md`](resultados/tab6_selecao.md) | a parcela de emendas singulares mudou com a regra? |
| [`tab7_singulares_x_plurais.md`](resultados/tab7_singulares_x_plurais.md) | singulares contra plurais, 2015-2025 |
| [`tab8_tendencia.md`](resultados/tab8_tendencia.md) | a queda foi em 2014 ou já vinha antes? |
| [`tab9_premio_gold.md`](resultados/tab9_premio_gold.md) | o prêmio de 2015-2020 com todas as emendas |
| [`tab10_viabilidade_causal.md`](resultados/tab10_viabilidade_causal.md) | pilotos dos desenhos causais |
| [`tab11`](resultados/tab11_cesta_moedas.md), [`tab12`](resultados/tab12_premio_por_moeda.md), [`tab13`](resultados/tab13_moedas_por_partido.md) | as moedas: valores por ano, prêmio de cada uma e partidos |
| [`tab14`](resultados/tab14_quem_recebe_antes.md), [`tab15`](resultados/tab15_espera_por_partido.md) | quem o governo paga primeiro: comissão contra individual, na saúde |
| [`tab16`](resultados/tab16_mesmo_deputado.md), [`tab17`](resultados/tab17_fila_por_ano.md), [`tab18`](resultados/tab18_mudanca_por_partido.md) | o mesmo deputado antes e depois de o partido entrar ou sair do governo |
| [`tab19`](resultados/tab19_perder_a_cadeira.md) | perder a reeleição e a posição na fila: 2018, 2022 e o plano para 2027 |

## Dados

| Dado | Fonte |
|---|---|
| Emendas, autores e execução por linha do orçamento, 2002-2020 | Bases Access "Execução da LOA e de Emendas" da Câmara (Conof). As de 2018 a 2020 estão no servidor, mas não na página. A de 2003 é de abril (serve só ao 1º estágio); a de 2021 é de outubro (não usada). |
| Votos e orientação do governo, 2001-2006 | Serviço SitCamaraWS da Câmara |
| Votos 2007-2020, ministros (Ipea), comissões | [`chamberofdeputiesBrazil`](https://github.com/vinicius-dourado/chamberofdeputiesBrazil) |
| Execução por emenda, 2015-2025 (só para conferir) | gold do `emendas-parlamentares` (precisa de `GCS_SA_KEY_JSON`) |

O painel final, com uma linha por deputado e ano, está em [`insumos/painel_deputado_ano.csv`](insumos/painel_deputado_ano.csv).

## Como rodar

```bash
apt-get install mdbtools p7zip-full
pip install pandas pyarrow statsmodels linearmodels scipy matplotlib duckdb gcsfs
cd projeto-mestrado/05-graton-emendas-singulares
CHAMBER_DIR=/caminho/chamberofdeputiesBrazil python codigo/rodar_tudo.py
```

Os passos 1 e 2 baixam cerca de 600 MB para `../03-indice-custo-governo/dados/camara/`, fora do Git, e reusam as funções da [pasta 03](../03-indice-custo-governo).

## Diferenças em relação ao artigo

- **Período:** 2002-2017 no lugar de 2000-2017, e sem 2003 no 2º estágio. Não há bases de 2000 e 2001 no servidor.
- **Observações:** o artigo tem 2.718 deputado-anos; nós, 5.306. O artigo não explica por que são tão poucos.
- **Linha exata:** o valor executado é da linha do orçamento. Em 1% a 10% das linhas singulares, conforme o ano, a linha tinha também dinheiro do governo, às vezes bilhões. A coluna principal só usa linhas em que a emenda é pelo menos 99% da dotação. A coluna 1 da Tabela 3 mostra o resultado com todas.
- **Coligação:** partido com ministro em pelo menos metade dos meses do ano (Ipea). O artigo usa o Cebrap.
- **Comissões:** só há dados de 2007 em diante. A variável entra na coluna 3 e, como no artigo, não importa.
- **Escolha do modelo:** no artigo, o teste de Hausman aceita efeitos aleatórios (p = 0,51). Aqui ele rejeita (p < 0,001). Com efeitos fixos, o coeficiente dos votos é parecido (0,182), mas menos preciso (p = 0,152).

## Limites

- Os erros-padrão do 2º estágio não levam em conta que a razão de Mills foi estimada. Isso vale para o artigo também.
- O antes e depois tem 11 anos de um lado e 7 do outro (5 para a coligação). Outras coisas mudaram em 2014-2016: recessão, impeachment, troca de coalizão.
- Depois de 2014, parte das emendas é remanejada para outra linha durante o ano e some da nossa medida. Em 2020, isso atinge 19% das linhas exatas. O nível de execução recente fica, portanto, subestimado.
