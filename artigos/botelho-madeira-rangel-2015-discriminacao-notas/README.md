# Racial Discrimination in Grading: Evidence from Brazil

Botelho, Fernando, Ricardo A. Madeira e Marcos A. Rangel. 2015. "Racial Discrimination in Grading: Evidence from Brazil." *American Economic Journal: Applied Economics* 7(4): 37–52. DOI: [10.1257/app.20140352](https://doi.org/10.1257/app.20140352).

- Working paper (FEA-USP, 2015/04): <https://econpapers.repec.org/paper/spawpaper/2015wpecon4.htm>
- Versão preliminar pública ("Discrimination Goes to School", jan. 2014): <https://webarchive.ucr.edu/economics.ucr.edu/wp-content/uploads/2019/10/de-Almeida-Rangel-paper-for-1-31-14-job-talk-seminar.pdf>
- Pacote de replicação (openICPSR 113617): <https://doi.org/10.3886/E113617V1>

## Pergunta

Professores atribuem notas de Matemática menores a alunos negros do que a alunos brancos com a mesma proficiência medida por uma prova de correção cega?

## Dados

Alunos do 8º ano (último ano do fundamental II) do estado de São Paulo em 2010. A prova cega é o SARESP (escala TRI); as notas do professor vêm dos boletins, ligados por identificador individual aos registros de matrícula e de alocação professor–turma.

O pacote no openICPSR traz `data/racial_discrimination_grading_AEJ.dta` (56,9 MB), uma pasta `do-files/` (Stata) e um README em PDF. O download é gratuito, mas exige conta no openICPSR e aceite dos termos de uso. Coloque o `.dta` em `dados/` (a pasta é ignorada pelo Git).

Amostra da versão de 2014: cerca de 352 mil alunos em 11.475 turmas, após exigir boletim e prova para pelo menos 75% da turma, turma com mais de uma raça e no mínimo 10 alunos. A amostra da versão publicada deve ser conferida no README do pacote.

## Especificação

Modelo principal, com efeito fixo de turma (que absorve o padrão de correção de cada professor):

$$g_{ir} = \delta_0 + \delta_1\, \text{score}_{ir} + \beta\, \text{Negro}_{ir} + x_{ir}'\gamma + \eta_r + \varepsilon_{ir}$$

- $g_{ir}$: avaliação do professor, em quatro versões: nota de Matemática (0–10); indicador de nota ≥ 5 (competência mínima); indicador de nota acima da média da turma; indicador de nota acima da mediana da turma.
- $\text{score}_{ir}$: nota padronizada do SARESP de Matemática.
- $\text{Negro}_{ir}$: raça autodeclarada (comparação negros × brancos; demais categorias entram como controles).
- $x_{ir}$: provas de Português e redação, idade (polinômio de 2ª ordem em meses), sexo e status socioeconômico (educação e idade da mãe, casa própria, carros etc.). Na robustez: comportamento (faltas, lição de casa, relato dos pais e da escola) e notas do ano anterior.
- Erros-padrão agrupados por turma.
- Erro de medida na prova: 2SLS com a nota do SARESP do ano anterior como instrumento da nota corrente.
- Heterogeneidade por características do aluno e do professor.

Resultados da versão de 2014, para referência (coeficiente de Negro, modelo completo): nota −0,10 ponto; competência mínima −1,1 p.p.; acima da média −3,0 p.p.; acima da mediana −3,1 p.p. Os números da versão publicada (AEJ) serão a meta da replicação.

## Status

- [x] Artigo e pacote de replicação identificados
- [ ] Baixar o pacote do openICPSR e colocar o `.dta` em `dados/`
- [ ] Ler os do-files e mapear variáveis
- [ ] Estatísticas descritivas
- [ ] Tabelas principais (MQO com efeito fixo de turma)
- [ ] Robustez e IV
- [ ] Comparação com os números publicados

## Código

- `codigo/01_inspecionar_dados.py`: lê o `.dta` e lista variáveis, rótulos e tamanho da amostra.
