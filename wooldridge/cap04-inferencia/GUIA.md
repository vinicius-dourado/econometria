# Guia de estudo: inferência na regressão múltipla (Wooldridge, capítulo 4)

O guia deste capítulo agora é um notebook, para ler e rodar no navegador, sem instalar nada:

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vinicius-dourado/econometria/blob/main/wooldridge/cap04-inferencia/cap04-inferencia.ipynb)

Arquivo: [`cap04-inferencia.ipynb`](cap04-inferencia.ipynb). O GitHub também mostra o notebook já executado, com todas as saídas e gráficos.

## Roteiro

Cada exemplo começa olhando os dados que vai usar, antes de qualquer teste.

1. **Por que precisamos de testes:** a mesma regressão em 5 amostras sorteadas de 100 pessoas; vocabulário (H0, H1, valor crítico, p-valor); simulação da distribuição t.
2. **O teste t:** unilateral (WAGE1), bilateral e p-valor (GPA1), unilateral à esquerda e forma funcional (MEAP93), β igual a outro número (CAMPUS e HPRICE2).
3. **Significância estatística × econômica:** 401K (significante e pequeno) e JTRAIN (grande e impreciso, com só 29 empresas).
4. **Intervalos de confiança e combinações:** IC de 95% (RDCHEM), o que "95%" quer dizer (simulação), teste de β₁ = β₂ e reparametrização (TWOYEAR).
5. **O teste F:** exclusão com multicolinearidade (MLB1), mesma amostra nos dois modelos (BWGHT, com a checagem de valores faltando), F geral, F = t², restrições gerais (HPRICE1) e tabela no formato de artigo (MEAP93).
6. **Hipóteses e receita de bolso**, com o comando do Python para cada teste.
7. **Exercícios:** C1, C2, C3, C5, C6 e C8, mais quatro perguntas conceituais. As respostas ficam escondidas.
8. **Para onde isso leva:** ligação com o artigo de Botelho, Madeira e Rangel, glossário PT-EN e mapa notebook × livro.

A versão anterior deste guia, em texto, está no histórico do Git.
