"""Gabarito dos exercícios da parte 6 do GUIA.md (exercícios em computador C1 a C6 do capítulo 1).

Tente resolver cada exercício sozinho antes de rodar este script. Cada resposta
imprime os números e, abaixo, a interpretação esperada. Nenhuma regressão:
só contagens, médias, desvios-padrão e correlações.

Uso: python codigo/03_exercicios_gabarito.py
"""
import numpy as np

from comum import br, carregar, leia, pct, titulo

# ---------------------------------------------------------------------------
titulo("Exercício 1 (C1). Escolaridade e salário (base WAGE1)")
d = carregar("wage1")
print(f"(i)  Anos de estudo: média {br(d.educ.mean(), 2)}, mínimo {d.educ.min()}, máximo {d.educ.max()}")
leia(f"O trabalhador médio estudou {br(d.educ.mean(), 1)} anos: um pouco mais que o ensino médio completo nos EUA (12).")
leia(f"Há quem não tenha estudado nada ({(d.educ == 0).sum()} pessoas com 0) e quem tenha pós-graduação (18).")
print(f"(ii) Salário por hora médio: US$ {br(d.wage.mean(), 2)}")
leia("Parece baixíssimo para quem pensa em salários de hoje. É porque está em dólares de 1976: os preços")
leia("eram muito menores. Comparar valores de épocas diferentes exige corrigir pela inflação.")
IPC_1976, IPC_2013 = 56.9, 232.957
fator = IPC_2013 / IPC_1976
print(f"(iii) IPC dos EUA: 1976 = {br(IPC_1976, 1)}, 2013 = {br(IPC_2013, 3)}. Fator: {br(IPC_2013, 3)} / {br(IPC_1976, 1)} = {br(fator, 2)}")
print(f"(iv) Salário médio em dólares de 2013: {br(d.wage.mean(), 2)} x {br(fator, 2)} = US$ {br(d.wage.mean() * fator, 2)} por hora")
leia(f"Os preços em 2013 eram {br(fator, 1)} vezes os de 1976. Corrigido, o salário médio vira US$ {br(d.wage.mean() * fator, 2)}")
leia("por hora: agora parece um salário razoável. O IPC (índice de preços ao consumidor) mede o custo de uma")
leia("cesta fixa de compras; dividir dois IPCs diz quantas vezes os preços subiram entre as duas datas.")
mulheres, homens = int(d.female.sum()), int((d.female == 0).sum())
print(f"(v)  Mulheres: {mulheres}   Homens: {homens}   (total {len(d)})")
leia(f"Amostra quase meio a meio: {pct(mulheres / len(d))} de mulheres. Como female é 0/1, somar a coluna conta as mulheres.")

# ---------------------------------------------------------------------------
titulo("Exercício 2 (C2). Cigarro na gravidez (base BWGHT)")
b = carregar("bwght")
fumou = b.cigs > 0
print(f"(i)   Mulheres: {len(b)}   Fumaram durante a gravidez: {fumou.sum()} ({pct(fumou.mean())})")
print(f"(ii)  Cigarros por dia, média de todas: {br(b.cigs.mean(), 2)}")
print(f"      Mediana: {br(b.cigs.median(), 0)}   Proporção que fumou zero: {pct((b.cigs == 0).mean())}")
leia(f"A média ({br(b.cigs.mean(), 1)} cigarros por dia) NÃO descreve a mulher típica: {pct((b.cigs == 0).mean(), 0)} não fumaram nada")
leia("(a mediana é 0). A média mistura muitos zeros com poucas fumantes que fumam bastante.")
print(f"(iii) Cigarros por dia entre as que fumaram: {br(b[fumou].cigs.mean(), 2)}")
leia(f"Entre as fumantes, a média é {br(b[fumou].cigs.mean(), 1)} cigarros por dia, bem mais de meio maço (um maço = 20).")
leia("Ela é maior que a de (ii) porque exclui os zeros. Escolher a população certa muda a resposta.")
print(f"(iv)  Anos de estudo do pai: média {br(b.fatheduc.mean(), 2)}   observações com o dado: {b.fatheduc.notna().sum()} de {len(b)}")
leia(f"Só {b.fatheduc.notna().sum()} das {len(b)} mães informaram a escolaridade do pai: o dado está faltando (missing)")
leia("nas outras. O pandas ignora os valores faltantes ao calcular a média, por isso a conta usa menos linhas.")
print(f"(v)   Renda familiar: média US$ {br(1000 * b.faminc.mean(), 0)}, desvio-padrão US$ {br(1000 * b.faminc.std(), 0)}")
leia("faminc está em MIL dólares de 1988; multiplicando por 1000 fica em dólares. O desvio-padrão grande")
leia(f"(US$ {br(1000 * b.faminc.std(), 0)}) mostra que as famílias são muito desiguais em renda.")

# ---------------------------------------------------------------------------
titulo("Exercício 3 (C3). Escolas de Michigan (base MEAP01)")
e = carregar("meap01")
print(f"(i)   math4: máximo {br(e.math4.max(), 1)}, mínimo {br(e.math4.min(), 1)}")
leia("math4 é a PORCENTAGEM de alunos do 4º ano com desempenho satisfatório em matemática. Vai de 0 a 100,")
leia("então esses extremos fazem sentido: há escolas em que ninguém passou e escolas em que todos passaram.")
cem = (e.math4 == 100).sum()
print(f"(ii)  Escolas com 100% de aprovação em matemática: {cem} ({pct(cem / len(e))} de {len(e)})")
print(f"(iii) Escolas com exatamente 50%: {(e.math4 == 50).sum()}")
print(f"(iv)  Média de aprovação: matemática {br(e.math4.mean(), 2)}%   leitura {br(e.read4.mean(), 2)}%")
leia("Em média, a aprovação é maior em matemática: o teste de LEITURA é o mais difícil de passar.")
r = e.math4.corr(e.read4)
print(f"(v)   Correlação entre math4 e read4: {br(r, 3)}")
leia("Alta e positiva: escolas que vão bem em matemática tendem a ir bem em leitura. Faz sentido: as duas")
leia("dependem das mesmas coisas (renda das famílias, qualidade da escola).")
print(f"(vi)  Gasto por aluno (exppp): média US$ {br(e.exppp.mean(), 2)}, desvio-padrão US$ {br(e.exppp.std(), 2)}")
leia(f"O desvio-padrão é cerca de {pct(e.exppp.std() / e.exppp.mean(), 0)} da média: há variação, mas a maioria das escolas gasta")
leia(f"entre US$ {br(e.exppp.mean() - e.exppp.std(), 0)} e US$ {br(e.exppp.mean() + e.exppp.std(), 0)} (média ± 1 DP). Não é uma diferença gigantesca.")
exata = 100 * (6000 / 5500 - 1)
aprox = 100 * (np.log(6000) - np.log(5500))
print(f"(vii) Escola A gasta 6.000 e B, 5.500. Diferença exata: 100 x (6000/5500 - 1) = {br(exata, 2)}%")
print(f"      Aproximação com log: 100 x [log(6000) - log(5500)] = {br(aprox, 2)}%")
leia(f"A gasta {br(exata, 1)}% a mais que B. A diferença de logs × 100 dá {br(aprox, 1)}%, perto do valor exato.")
leia("A aproximação 'diferença de log ≈ variação percentual' é boa para variações pequenas e piora para")
leia("as grandes. Ela será usada o tempo todo a partir do capítulo 2.")

# ---------------------------------------------------------------------------
titulo("Exercício 4 (C4). Treinamento profissional (base JTRAIN2)")
j = carregar("jtrain2")
t, nt = j[j.train == 1], j[j.train == 0]
print(f"(i)   Fração que recebeu treinamento: {br(j.train.mean(), 3)} ({len(t)} de {len(j)})")
print(f"(ii)  re78 médio: treinados {br(t.re78.mean(), 3)}, não treinados {br(nt.re78.mean(), 3)} (mil US$ de 1982)")
print(f"      Diferença: {br(t.re78.mean() - nt.re78.mean(), 3)} mil = US$ {br(1000 * (t.re78.mean() - nt.re78.mean()), 0)} por ano")
leia(f"É uma diferença economicamente GRANDE: {pct(t.re78.mean() / nt.re78.mean() - 1, 0)} a mais que a renda média de quem não foi treinado.")
print(f"(iii) Desempregados o ano todo de 1978: treinados {pct(t.unem78.mean())}, não treinados {pct(nt.unem78.mean())}")
leia(f"Entre os treinados, {pct(t.unem78.mean(), 0)} ficaram desempregados o ano inteiro; entre os outros, {pct(nt.unem78.mean(), 0)}.")
leia(f"Uma diferença de {br(100 * (nt.unem78.mean() - t.unem78.mean()), 0)} pontos percentuais, também grande.")
print("(iv)  O programa parece eficaz: mais renda e menos desemprego entre os treinados.")
leia("Para ser mais convincente: (1) conferir que os grupos eram parecidos ANTES (re74, re75, idade, estudo),")
leia("o que a Lição 2.3 fez; (2) medir se as diferenças podem ser fruto do acaso (testes, capítulo 4);")
leia("(3) saber como os participantes foram escolhidos. Aqui houve sorteio, o que dá força causal às diferenças.")

# ---------------------------------------------------------------------------
titulo("Exercício 5 (C5). Fecundidade em Botsuana (base FERTIL2)")
f = carregar("fertil2")
print(f"(i)   Filhos por mulher: mínimo {int(f.children.min())}, máximo {int(f.children.max())}, média {br(f.children.mean(), 2)}")
leia(f"As {len(f)} mulheres têm, em média, {br(f.children.mean(), 1)} filhos vivos; há quem não tenha nenhum e quem tenha 13.")
print(f"(ii)  Casas com eletricidade: {pct(f.electric.mean())} (dado faltando para {f.electric.isna().sum()} mulheres)")
com, sem = f[f.electric == 1].children.mean(), f[f.electric == 0].children.mean()
print(f"(iii) Filhos, média: com eletricidade {br(com, 3)}   sem eletricidade {br(sem, 3)}")
leia(f"Quem tem luz elétrica em casa tem, em média, {br(sem - com, 2)} filho a menos.")
print(f"      Idade média: com eletricidade {br(f[f.electric == 1].age.mean(), 1)}   sem {br(f[f.electric == 0].age.mean(), 1)}")
print(f"      Anos de estudo médios: com eletricidade {br(f[f.electric == 1].educ.mean(), 1)}   sem {br(f[f.electric == 0].educ.mean(), 1)}")
print(f"      Moram em cidade: com eletricidade {pct(f[f.electric == 1].urban.mean(), 0)}   sem {pct(f[f.electric == 0].urban.mean(), 0)}")
print("(iv)  Isso prova que a eletricidade CAUSA menos filhos? Não.")
leia("As mulheres com luz em casa estudaram muito mais (8,8 contra 5,4 anos) e quase todas moram em cidades.")
leia("Mais estudo e vida urbana reduzem o número de filhos por conta própria, com ou sem eletricidade.")
leia("A diferença de médias mistura o efeito da eletricidade com essas outras diferenças. Repare que a idade")
leia("vai no sentido contrário (as mulheres com luz são um pouco MAIS velhas, o que puxaria para mais filhos).")
leia("Para chegar perto do efeito ceteris paribus, é preciso comparar mulheres iguais em idade, estudo e")
leia("local de moradia (regressão múltipla, capítulo 3).")

# ---------------------------------------------------------------------------
titulo("Exercício 6 (C6). Homicídios e execuções nos condados americanos, 1996 (base COUNTYMURDERS)")
m = carregar("countymurders")
m = m[m.year == 1996]
print(f"(i)   Condados: {len(m)}   com zero homicídios: {(m.murders == 0).sum()} ({pct((m.murders == 0).mean(), 0)})")
print(f"      com ao menos uma execução: {(m.execs > 0).sum()}   maior número de execuções num condado: {int(m.execs.max())}")
leia("Metade dos condados não teve nenhum homicídio em 1996, e execuções são raríssimas: só 31 condados.")
print(f"(ii)  Homicídios: média {br(m.murders.mean(), 2)}, desvio-padrão {br(m.murders.std(), 2)}")
print(f"      Execuções:  média {br(m.execs.mean(), 3)}, desvio-padrão {br(m.execs.std(), 3)}")
leia("O desvio-padrão dos homicídios é seis vezes a média: a distribuição é muito concentrada. A maioria dos")
leia(f"condados tem 0 ou poucos casos, e uns poucos condados grandes têm centenas (o maior: {int(m.murders.max())}).")
leia("Execuções: quase sempre zero. Médias assim enganam; olhar mínimo, máximo e mediana ajuda.")
r = m.murders.corr(m.execs)
print(f"(iii) Correlação entre homicídios e execuções: {br(r, 3)}")
leia("Positiva: condados com mais execuções têm MAIS homicídios.")
print("(iv)  Isso mostra que a pena de morte não reduz homicídios? Não.")
leia("Como na Lição 2.1 (polícia e crime), a causalidade pode ir no sentido inverso: onde há mais homicídios")
leia("há mais condenações à morte. E condados grandes têm mais dos dois, só pelo tamanho da população.")
leia("Para estudar o efeito dissuasório seria preciso comparar condados iguais em tudo menos nas execuções,")
leia("ou acompanhar o mesmo condado no tempo (dados em painel, que esta base permite: capítulos 13 e 14).")
