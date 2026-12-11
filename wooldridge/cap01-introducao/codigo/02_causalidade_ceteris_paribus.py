"""Capítulo 1 do Wooldridge, seção 1.4: causalidade, ceteris paribus e experimentos.

Sem nenhuma regressão: só médias, proporções e correlações. A ideia é ver,
com dados do livro, por que "andar junto" não é "causar" e o que um
experimento aleatório resolve. Cada resultado vem seguido de linhas "->".
Leia junto com a parte 4 do GUIA.md.

Uso: python codigo/02_causalidade_ceteris_paribus.py
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from comum import RESULTADOS, br, carregar, leia, pct, titulo

# ---------------------------------------------------------------------------
titulo("Lição 2.1. Mais polícia, mais crime? (base CRIME2, Exemplo 1.5)")
c = carregar("crime2")
c87 = c[c.year == 87]
r = c87.crmrte.corr(c87.polpc)
print(f"Cidades em 1987: {len(c87)}")
print(f"Crimes por mil habitantes: média {br(c87.crmrte.mean(), 1)}   Policiais por mil habitantes: média {br(c87.polpc.mean(), 2)}")
print(f"Correlação entre policiais por habitante e crimes por habitante: {br(r, 2)}")
mediana = c87.polpc.median()
mais = c87[c87.polpc > mediana].crmrte.mean()
menos = c87[c87.polpc <= mediana].crmrte.mean()
print(f"Crimes por mil hab. nas 23 cidades com MAIS policiais: {br(mais, 1)}   nas 23 com MENOS: {br(menos, 1)}")
leia(f"As cidades com mais policiais têm MAIS crimes ({br(mais, 1)} contra {br(menos, 1)} por mil habitantes),")
leia(f"e a correlação é positiva ({br(r, 2)}). Ler isso como 'a polícia causa crime' seria um erro grosseiro.")
leia("O mais provável é o caminho inverso: cidades com muito crime CONTRATAM mais policiais. Isso se chama")
leia("causalidade reversa (ou simultaneidade). A pergunta causal do Exemplo 1.5 é outra: se pegarmos UMA")
leia("cidade e colocarmos mais policiais nela, mantendo tudo o mais igual (ceteris paribus), o crime cai?")
leia("A correlação entre cidades não responde a isso. O capítulo 16 trata de simultaneidade.")

# ---------------------------------------------------------------------------
titulo("Lição 2.2. Educação e salário: comparando pessoas parecidas (base WAGE2, Exemplo 1.4)")
w = carregar("wage2")
g12 = w.educ == 12
g16 = w.educ == 16
dif_bruta = w[g16].wage.mean() - w[g12].wage.mean()
print(f"Salário mensal médio, 12 anos de estudo (ensino médio): US$ {br(w[g12].wage.mean(), 0)}  (n = {g12.sum()})")
print(f"Salário mensal médio, 16 anos de estudo (faculdade):     US$ {br(w[g16].wage.mean(), 0)}  (n = {g16.sum()})")
print(f"Diferença bruta: US$ {br(dif_bruta, 0)} por mês")
leia(f"Quem tem faculdade ganha, em média, US$ {br(dif_bruta, 0)} a mais por mês do que quem parou no ensino")
leia("médio. Mas isso é o efeito da faculdade? Só se os dois grupos forem iguais em todo o resto.")
print(f"\nQI médio: 12 anos de estudo {br(w[g12].IQ.mean(), 1)}   16 anos de estudo {br(w[g16].IQ.mean(), 1)}")
leia("Não são: quem foi à faculdade tem QI médio bem maior. Parte da diferença de salário pode vir dessa")
leia("habilidade, não do diploma. O QI é um FATOR OBSERVADO que precisamos manter constante.")

w["faixa_qi"] = pd.qcut(w.IQ, 4, labels=["QI baixo", "QI médio-baixo", "QI médio-alto", "QI alto"])
linhas = []
for faixa, sub in w.groupby("faixa_qi", observed=True):
    s12, s16 = sub[sub.educ == 12], sub[sub.educ == 16]
    linhas.append((faixa, s12.wage.mean(), len(s12), s16.wage.mean(), len(s16), s16.wage.mean() - s12.wage.mean()))
print("\nDiferença de salário (16 anos − 12 anos), DENTRO de cada faixa de QI:")
print(f"{'faixa de QI':<16}{'12 anos':>10}{'(n)':>6}{'16 anos':>10}{'(n)':>6}{'diferença':>11}")
for faixa, m12, n12, m16, n16, dif in linhas:
    print(f"{faixa:<16}{br(m12, 0):>10}{n12:>6}{br(m16, 0):>10}{n16:>6}{br(dif, 0):>11}")
media_dentro = np.mean([l[5] for l in linhas])
print(f"Média simples das 4 diferenças dentro das faixas: US$ {br(media_dentro, 0)}   (bruta era US$ {br(dif_bruta, 0)})")
leia("Agora comparamos pessoas com QI parecido: é uma forma simples de 'manter o QI constante'.")
leia(f"A diferença cai de US$ {br(dif_bruta, 0)} para cerca de US$ {br(media_dentro, 0)}: uns {pct(1 - media_dentro / dif_bruta, 0)} da diferença bruta")
leia("vinham do QI, não do estudo. O que sobra é mais próximo de um efeito ceteris paribus, mas ainda não é")
leia("garantido: há fatores NÃO OBSERVADOS (motivação, contatos da família) que também podem diferir.")
leia("A regressão múltipla (capítulo 3) faz essa conta de forma sistemática, com várias variáveis ao mesmo tempo.")

# ---------------------------------------------------------------------------
titulo("Lição 2.3. Um experimento de verdade: treinamento profissional (base JTRAIN2, Exemplo 1.2)")
j2 = carregar("jtrain2")
t, nt = j2[j2.train == 1], j2[j2.train == 0]
print(f"Homens no experimento: {len(j2)}   sorteados para o treinamento: {len(t)}   não sorteados: {len(nt)}")
print(f"{'':<36}{'treinados':>11}{'não treinados':>15}")
for var, rot in [("age", "idade (anos)"), ("educ", "anos de estudo"), ("black", "proporção de negros"),
                 ("re75", "renda em 1975, ANTES (mil US$)")]:
    print(f"{rot:<36}{br(t[var].mean(), 2):>11}{br(nt[var].mean(), 2):>15}")
print(f"{'renda em 1978, DEPOIS (mil US$)':<36}{br(t.re78.mean(), 2):>11}{br(nt.re78.mean(), 2):>15}")
efeito = t.re78.mean() - nt.re78.mean()
print(f"Diferença em 1978: {br(efeito, 2)} mil dólares de 1982")
leia("A participação no treinamento foi decidida por SORTEIO. Por isso, antes do programa, os dois grupos")
leia("eram parecidos em idade, estudo, raça e renda de 1975 (as quatro primeiras linhas quase iguais).")
leia(f"Depois do programa, os treinados ganhavam US$ {br(1000 * efeito, 0)} a mais por ano, em dólares de 1982.")
leia(f"Como a renda média dos não treinados era só US$ {br(1000 * nt.re78.mean(), 0)}, isso é {pct(efeito / nt.re78.mean(), 0)} a mais.")
leia("Como o sorteio tornou os grupos iguais em tudo (até no que não medimos, como motivação), a diferença")
leia("de 1978 pode ser atribuída ao treinamento: é uma estimativa do efeito causal. É o ideal do ceteris paribus.")

# ---------------------------------------------------------------------------
titulo("Lição 2.4. O mesmo programa, sem sorteio (base JTRAIN3)")
j3 = carregar("jtrain3")
t3, nt3 = j3[j3.train == 1], j3[j3.train == 0]
print(f"Treinados: {len(t3)} (os mesmos de antes)   grupo de comparação: {len(nt3)} homens de uma pesquisa domiciliar")
print(f"{'':<36}{'treinados':>11}{'comparação':>12}")
for var, rot in [("age", "idade (anos)"), ("educ", "anos de estudo"), ("black", "proporção de negros"),
                 ("re75", "renda em 1975, ANTES (mil US$)")]:
    print(f"{rot:<36}{br(t3[var].mean(), 2):>11}{br(nt3[var].mean(), 2):>12}")
print(f"{'renda em 1978, DEPOIS (mil US$)':<36}{br(t3.re78.mean(), 2):>11}{br(nt3.re78.mean(), 2):>12}")
efeito3 = t3.re78.mean() - nt3.re78.mean()
print(f"Diferença em 1978: {br(efeito3, 2)} mil dólares de 1982")
leia("Agora o grupo de comparação NÃO foi sorteado: são homens comuns de uma pesquisa domiciliar. Eles já eram")
leia(f"muito diferentes antes do programa: ganhavam US$ {br(1000 * nt3.re75.mean(), 0)} em 1975, contra US$ {br(1000 * t3.re75.mean(), 0)} dos treinados.")
leia(f"A diferença em 1978 vira {br(efeito3, 2)} mil: o treinamento pareceria REDUZIR a renda em uns US$ {br(-1000 * efeito3, 0)}.")
leia("Os treinados são os mesmos; só mudou com quem comparamos. O número negativo não mede o treinamento,")
leia("mede o fato de o programa ter atendido pessoas muito mais pobres. É o problema central do capítulo 1:")
leia("sem ceteris paribus, uma diferença de médias mistura o efeito da política com as diferenças entre grupos.")

fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
for ax, (rot, a, b, nome_b) in zip(axes, [("Com sorteio (JTRAIN2)", t, nt, "não sorteados"),
                                          ("Sem sorteio (JTRAIN3)", t3, nt3, "comparação")]):
    xs = np.arange(2)
    ax.bar(xs - 0.2, [a.re75.mean(), a.re78.mean()], 0.4, label="treinados", color="C0")
    ax.bar(xs + 0.2, [b.re75.mean(), b.re78.mean()], 0.4, label=nome_b, color="C7")
    ax.set_xticks(xs, ["1975 (antes)", "1978 (depois)"])
    ax.set_title(rot)
    ax.legend(loc="upper left")
axes[0].set_ylabel("Renda anual média (mil US$ de 1982)")
fig.suptitle("Experimento: grupos iguais antes. Sem experimento: grupos muito diferentes antes.")
fig.tight_layout()
fig.savefig(RESULTADOS / "fig2_experimento_vs_observacional.png", dpi=150)
print("Figura salva em resultados/fig2_experimento_vs_observacional.png")

# ---------------------------------------------------------------------------
titulo("Lição 2.5. Simulação: adubo e colheita (Exemplo 1.3)")
rng = np.random.default_rng(2026)
n, efeito_verdadeiro = 1000, 10.0
qualidade = rng.normal(0, 1, n)          # qualidade da terra: afeta a colheita e NÃO é observada
ruido = rng.normal(0, 5, n)


def colheita(adubo):
    return 50 + efeito_verdadeiro * adubo + 15 * qualidade + ruido


sorteado = rng.integers(0, 2, n)                       # (a) adubo por sorteio
escolhido = (qualidade + rng.normal(0, 0.5, n) > 0).astype(int)  # (b) o agricultor aduba a terra boa
for rot, adubo in [("(a) adubo decidido por SORTEIO", sorteado), ("(b) adubo nas terras melhores", escolhido)]:
    y = colheita(adubo)
    dif = y[adubo == 1].mean() - y[adubo == 0].mean()
    dq = qualidade[adubo == 1].mean() - qualidade[adubo == 0].mean()
    print(f"{rot:<34} diferença de colheita {br(dif, 1):>6} sacas   diferença de qualidade da terra {br(dq, 2):>5}")
print(f"Efeito verdadeiro do adubo (nós criamos os dados): {br(efeito_verdadeiro, 1)} sacas por hectare")
leia("Numa simulação nós mesmos escrevemos a regra que gera a colheita, então sabemos o efeito verdadeiro: 10.")
leia("(a) Com sorteio, as terras adubadas e não adubadas têm a mesma qualidade média (diferença perto de 0),")
leia("e a diferença de colheita fica perto de 10: o sorteio isola o efeito do adubo.")
leia("(b) Se o agricultor aduba justamente a terra boa, a diferença de colheita soma dois efeitos: o do adubo")
leia("e o da terra melhor. O resultado fica muito acima de 10 e qualquer conclusão sobre o adubo sai errada.")
leia("Isso é viés de variável omitida (capítulo 3) antes de ter nome: a qualidade da terra está no erro e anda")
leia("junto com o adubo.")
