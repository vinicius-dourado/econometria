# Racial Discrimination in Grading: Evidence from Brazil

Botelho, Fernando, Ricardo A. Madeira e Marcos A. Rangel. 2015. "Racial Discrimination in Grading: Evidence from Brazil." *American Economic Journal: Applied Economics* 7(4): 37–52. DOI: [10.1257/app.20140352](https://doi.org/10.1257/app.20140352).

- Pacote de replicação (openICPSR 113617): <https://doi.org/10.3886/E113617V1>
- Working paper (FEA-USP, 2015/04): <https://econpapers.repec.org/paper/spawpaper/2015wpecon4.htm>

> **Primeiro contato com econometria?** Comece pelo [Guia didático](GUIA.md). Ele percorre o artigo tabela por tabela e explica cada ferramenta (regressão, controles, efeitos fixos, cluster, erro de medida, variáveis instrumentais, interações) com números calculados nestes dados.

**Status: replicado.** Todas as tabelas e a figura do artigo foram reproduzidas em Python. Os coeficientes, erros-padrão, testes F e estatísticas J batem com o publicado até a terceira casa decimal, com as poucas exceções listadas abaixo.

## Pergunta

Professores dão notas de Matemática menores a alunos negros do que a alunos brancos com a mesma proficiência, medida por uma prova de correção cega (SARESP)?

## Dados

Alunos do 8º ano da rede estadual de São Paulo em 2010: 277.444 alunos em 10.614 turmas de 3.511 escolas. A nota do professor vem do boletim, a prova cega é o SARESP (escala TRI) e os controles vêm dos questionários de pais e alunos e dos registros da escola.

O arquivo `racial_discrimination_grading_AEJ.dta` (57 MB) está no pacote do openICPSR. O download é gratuito, mas exige conta e aceite dos termos de uso. Coloque o arquivo em `dados/`, pasta que o Git ignora.

## Especificação

$$g_{ir} = f(\text{score}_{ir}) + \alpha_3\, \text{Negro}_{ir} + x_{ir}'\beta + \eta_r + \varepsilon_{ir}$$

- $g_{ir}$: nota de Matemática dada pelo professor (z-score). Variantes: aprovado (nota ≥ 5) e acima da mediana da turma, em escala 0–100.
- $f(\cdot)$: polinômio de 4ª (ou 3ª) ordem na prova de Matemática, interagido com a prova de Leitura, mais a prova de Leitura.
- Raça: indicadores de negro, pardo e outra (brancos são a base).
- $x_{ir}$: sexo, idade, nota de Matemática de 2009, contexto familiar e comportamento (relatado pelos pais, pela escola e pelo próprio aluno).
- $\eta_r$: efeito fixo de turma. Erros-padrão agrupados por turma.
- IV: as notas de 2010 são instrumentadas pelas notas do SARESP de anos anteriores e pela prova de Ciências de 2008, por GMM em dois passos (`xtivreg2, fe gmm`).
- O "efeito marginal da proficiência" é a derivada de $f$ avaliada na média dos alunos negros na prova de Matemática e na média da amostra na prova de Leitura.

## Correspondência entre os do-files e o artigo

A numeração dos do-files não é a mesma do artigo:

| Artigo | Do-file original | Script Python |
|---|---|---|
| Figura 1 | `replicate_figure1.do` | `codigo/02_figura1.py` |
| Tabela 1 | `replicate_table1.do`, colunas 1–7 | `codigo/03_tabela1_mqo.py` |
| Tabela 2 | `replicate_table1.do`, colunas 7–11 | `codigo/04_tabela2_iv.py` |
| Tabela 3 | `replicate_table2.do` | `codigo/05_tabela3_subamostras.py` |
| Tabela 4 | `replicate_table3.do` | `codigo/06_tabela4_aprendizado.py` |
| Tabela A1 | `replicate_tableA1.do` | `codigo/07_tabelaA1_descritivas.py` |
| Guia didático | (não existe no original) | `codigo/08_licoes.py` |

`codigo/comum.py` traz as listas de controles do do-file mestre e os estimadores: MQO com efeito fixo via `pyfixest` e IV-GMM com efeito fixo via transformação within por turma e `linearmodels.IVGMM`, com pesos e variância agrupados por turma.

## Como rodar

```bash
pip install -r ../../requirements.txt
python codigo/rodar_tudo.py   # cerca de 2 minutos
```

As tabelas saem em `resultados/*.csv`, cada uma com os valores publicados ao lado, e a figura em `resultados/figura1_lowess.png`.

## Resultados principais (coeficiente de Negro)

| | Publicado | Replicado |
|---|---|---|
| Tabela 1, diferença bruta | −0,338 (0,007) | −0,338 (0,007) |
| Tabela 1, col. 7, MQO-FE com todos os controles | −0,040 (0,004) | −0,040 (0,004) |
| Tabela 2, col. 5, IV-FE | −0,020 (0,005) | −0,020 (0,005) |
| Tabela 2, col. 6, aprovado (0–100) | −0,568 (0,205) | −0,568 (0,204) |
| Tabela 2, col. 7, acima da mediana (0–100) | −1,137 (0,274) | −1,137 (0,274) |
| Tabela 4A, professor já conhecia o aluno | −0,005 (0,010) | −0,005 (0,010) |
| Tabela 4A, primeiro ano com o professor | −0,024 (0,006) | −0,024 (0,006) |

Leitura: com a mesma proficiência e o mesmo comportamento, alunos negros recebem nota 0,02 desvio-padrão menor. A diferença some quando o professor já conhecia o aluno de anos anteriores, o que os autores interpretam como discriminação estatística (informação incompleta).

## Diferenças em relação ao publicado

Elas são todas pequenas e numéricas:

- **Efeito marginal da proficiência nas colunas 6 e 7 da Tabela 2:** 4,199 contra 4,209 e 28,768 contra 28,776. Os coeficientes de Negro e as estatísticas J batem.
- **Testes χ² dos blocos de controles nos modelos IV:** diferenças de até 0,1% (por exemplo, 1.672,42 contra 1.672,07). As diferenças vêm da precisão numérica do GMM em dois passos.
- **Tabela 3, professor há menos tempo na escola:** efeito marginal de 0,362 contra 0,367. Coeficiente de Negro, J e tamanhos de amostra batem.
- **Tabela 4C:** efeito marginal de 0,545 contra 0,546 e diferença de −0,061 contra −0,062.

## Decisões de implementação

- **Ponto de avaliação do efeito marginal:** os autores não documentam onde ele é avaliado. Avaliar Leitura na média dos negros dá 0,204 em vez de 0,208 na Tabela 1, col. 4. Avaliar na média da amostra reproduz os valores publicados. Na Tabela 3, o ponto de avaliação é a média da amostra completa, não a da subamostra.
- **Turmas com um único aluno:** o `xtivreg2` as descarta, e a replicação também. Isso só altera as contagens da Tabela 3 (professor negro/pardo).
- **Escala das variáveis:** os polinômios de 4ª ordem dos instrumentos (escala TRI, ~10⁹) são padronizados antes da estimação. O GMM é invariante a essa mudança, e os coeficientes são convertidos de volta.
