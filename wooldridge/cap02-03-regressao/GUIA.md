# Guia de estudo: regressão simples e múltipla (Wooldridge, capítulos 2 e 3)

O guia destes capítulos agora é um notebook, para ler e rodar no navegador, sem instalar nada:

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vinicius-dourado/econometria/blob/main/wooldridge/cap02-03-regressao/cap02-03-regressao.ipynb)

Arquivo: [`cap02-03-regressao.ipynb`](cap02-03-regressao.ipynb). O GitHub também mostra o notebook já executado, com todas as saídas e gráficos.

## Roteiro

Cada parte começa explorando os dados que vai usar, antes de qualquer regressão.

1. **Explorando os dados de salários (WAGE1):** tamanho da base, unidades, média, desvio-padrão, quartis, histogramas, gráfico de dispersão e correlação.
2. **Regressão simples (cap. 2):** um exemplo de 3 pessoas feito à mão; a reta de MQO nos dados reais; o que quer dizer "u não ter relação com x"; valores previstos e resíduos; R²; como ler a saída do statsmodels; unidades; logaritmos e elasticidade; simulação do não viés; erro-padrão.
3. **Regressão múltipla (cap. 3):** exploração da GPA1; *ceteris paribus*; parcializar; a equação de salários; R² e R² ajustado; multicolinearidade e FIV.
4. **Viés de variável omitida (seção 3.3):** exploração da WAGE2 (QI × estudo); regressão com e sem QI; a fórmula do viés; tabela de sinais; simulação com variável omitida e com variável irrelevante.
5. **As hipóteses RLS e RLM**, em uma tabela.
6. **Exercícios:** C1, C3 e C4 do cap. 2; C1 e C2 do cap. 3; dois extras; três perguntas conceituais. As respostas ficam escondidas.
7. **Para onde isso leva:** ligação com o artigo de Botelho, Madeira e Rangel, glossário PT-EN e mapa notebook × livro.

A versão anterior deste guia, em texto, está no histórico do Git.
