"""Capítulo 1 do Wooldridge, seção 1.3: a estrutura dos dados econômicos.

Mostra os quatro tipos de base de dados do livro (corte transversal, série
temporal, cortes transversais agrupados e painel) com bases do próprio livro.
Cada resultado vem seguido de linhas "->" com o que ele quer dizer.
Leia junto com a parte 3 do GUIA.md.

Uso: python codigo/01_tipos_de_dados.py
"""
import matplotlib.pyplot as plt
import pandas as pd

from comum import RESULTADOS, br, carregar, leia, pct, titulo

pd.set_option("display.width", 120)
pd.set_option("display.float_format", lambda v: br(v, 2))

# ---------------------------------------------------------------------------
titulo("Lição 1.1. Corte transversal: trabalhadores em 1976 (base WAGE1, como na Tabela 1.1)")
d = carregar("wage1")
tab = d[["wage", "educ", "exper", "female", "married"]].head(6)
tab.index = range(1, 7)
tab.index.name = "obsno"
print(tab)
print(f"\nLinhas (observações): {len(d)}   Colunas (variáveis): {d.shape[1]}")
leia("Cada LINHA é uma pessoa diferente, observada uma única vez (em 1976). Cada COLUNA é uma")
leia("característica: wage = salário por hora em US$; educ = anos de estudo; exper = anos de experiência;")
leia("female = 1 se mulher, 0 se homem; married = 1 se casado(a). Variáveis 0/1 se chamam binárias (dummies).")
p = d.iloc[0]
leia(f"Leitura da linha 1: uma mulher (female = 1), não casada (married = 0), com {int(p.educ)} anos de estudo,")
leia(f"{int(p.exper)} anos de experiência, que ganha US$ {br(p.wage, 2)} por hora.")
embaralhada = d.sample(frac=1, random_state=0)
print(f"\nMédia do salário na ordem original: {br(d.wage.mean(), 4)}  |  com as linhas embaralhadas: {br(embaralhada.wage.mean(), 4)}")
leia("A ordem das linhas não importa num corte transversal: embaralhar não muda nenhuma conta.")
leia("O que importa é que as pessoas tenham sido sorteadas da população (amostragem aleatória).")
print(f"Proporção de mulheres: {pct(d.female.mean())}   Proporção de casados: {pct(d.married.mean())}")
leia("A média de uma variável 0/1 é a proporção de 1s. Média de female = proporção de mulheres na amostra.")

# ---------------------------------------------------------------------------
titulo("Lição 1.2. Série temporal: salário mínimo e desemprego em Porto Rico (base PRMINWGE, como na Tabela 1.3)")
s = carregar("prminwge")
tab = s[["year", "avgmin", "avgcov", "prunemp", "prgnp"]].head(5)
tab.index = range(1, 6)
tab.index.name = "obsno"
print(tab)
print(f"\nAnos: de {s.year.min()} a {s.year.max()}, {len(s)} observações (uma por ano)")
leia("Agora cada LINHA é um ANO, não uma pessoa. É sempre a mesma unidade (Porto Rico) acompanhada no tempo.")
leia("avgmin = salário mínimo médio, em US$ por hora; avgcov = fração dos trabalhadores cobertos pela lei do")
leia("mínimo (0,20 = 20%); prunemp = taxa de desemprego, em %; prgnp = PNB de Porto Rico, em milhões de dólares.")
leia(f"Leitura de 1950: o mínimo médio era US$ {br(s.avgmin[0], 3)} por hora, cobria {pct(s.avgcov[0], 0)} dos trabalhadores,")
leia(f"e o desemprego era {br(s.prunemp[0], 1)}%.")
correl = s.prunemp.corr(s.prunemp.shift(1))
print(f"Correlação entre o desemprego de um ano e o do ano anterior: {br(correl, 2)}")
leia("Quase 1: o desemprego deste ano é muito parecido com o do ano passado. Numa série temporal as")
leia("observações NÃO são independentes entre si, e a ORDEM das linhas carrega informação. Embaralhar os anos")
leia("destruiria a série. Por isso séries temporais têm capítulos próprios no livro (10 a 12).")

fig, ax1 = plt.subplots(figsize=(8, 4.5))
ax1.plot(s.year, s.prunemp, color="C3", lw=2, label="desemprego (%), eixo da esquerda")
ax1.set_xlabel("Ano")
ax1.set_ylabel("Taxa de desemprego (%)", color="C3")
ax2 = ax1.twinx()
ax2.plot(s.year, s.avgcov, color="C0", lw=2, ls="--", label="cobertura do mínimo, eixo da direita")
ax2.set_ylabel("Fração coberta pelo salário mínimo", color="C0")
ax1.set_title("Série temporal: Porto Rico, 1950-1987 (uma observação por ano)")
fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.88))
fig.tight_layout()
fig.savefig(RESULTADOS / "fig1_serie_temporal_porto_rico.png", dpi=150)
print("Figura salva em resultados/fig1_serie_temporal_porto_rico.png")
r = s.avgcov.corr(s.prunemp)
a = s.set_index("year")
print(f"Correlação entre cobertura do mínimo e desemprego, 1950-1987: {br(r, 2)}")
print(f"  1950 -> 1970: cobertura {br(a.avgcov[1950], 2)} -> {br(a.avgcov[1970], 2)}, desemprego {br(a.prunemp[1950], 1)}% -> {br(a.prunemp[1970], 1)}%")
print(f"  1970 -> 1982: cobertura {br(a.avgcov[1970], 2)} -> {br(a.avgcov[1982], 2)}, desemprego {br(a.prunemp[1970], 1)}% -> {br(a.prunemp[1982], 1)}%")
leia(f"A correlação no período todo é positiva ({br(r, 2)}): mais cobertura do mínimo, mais desemprego. Mas olhe")
leia("os subperíodos: de 1950 a 1970 a cobertura mais que dobrou e o desemprego CAIU; depois de 1970 os dois")
leia("subiram, numa época de choques do petróleo e recessões que atingiram toda a economia. Uma correlação")
leia("calculada sobre uma série inteira pode refletir esses outros acontecimentos, não o efeito do mínimo.")
leia("Medir o efeito ceteris paribus exige controlar por eles: é o que o capítulo 10 faz com esta mesma base.")

# ---------------------------------------------------------------------------
titulo("Lição 1.3. Cortes transversais agrupados: vendas de casas em 1978 e 1981 (base HPRICE3)")
h = carregar("hprice3")
por_ano = h.groupby("year").price.agg(["count", "mean"])
por_ano.columns = ["casas vendidas", "preço médio (US$)"]
print(por_ano)
leia("Duas amostras de casas vendidas, uma em 1978 e outra em 1981, empilhadas numa só tabela, com a")
leia("coluna 'year' dizendo de que ano é cada linha. São casas DIFERENTES em cada ano: não seguimos a mesma")
leia("casa no tempo. Por isso os dois anos têm números de observações diferentes.")
m78, m81 = por_ano["preço médio (US$)"]
leia(f"O preço médio passou de US$ {br(m78, 0)} para US$ {br(m81, 0)}, alta de {pct(m81 / m78 - 1, 0)}. Juntar os anos")
leia("permite ver como algo mudou entre os períodos. O livro usa esta base no capítulo 13 para medir o efeito")
leia("de um incinerador de lixo, construído a partir de 1981, sobre o preço das casas próximas.")

# ---------------------------------------------------------------------------
titulo("Lição 1.4. Dados em painel: os mesmos trabalhadores de 1980 a 1987 (base WAGEPAN)")
pn = carregar("wagepan")
tab = pn[["nr", "year", "lwage", "educ", "exper", "union"]].head(10)
tab.index = range(1, 11)
print(tab)
n_pessoas = pn.nr.nunique()
anos = sorted(pn.year.unique())
print(f"\nPessoas diferentes: {n_pessoas}   Anos: {anos[0]} a {anos[-1]} ({len(anos)} anos)   Linhas: {len(pn)} = {n_pessoas} x {len(anos)}")
leia("Num painel, a MESMA unidade aparece várias vezes, uma por período. A coluna 'nr' identifica a pessoa:")
leia("as 8 primeiras linhas são todas da pessoa nr = 13, de 1980 a 1987. lwage = log do salário por hora;")
leia("union = 1 se sindicalizado naquele ano.")
leia("Repare: educ fica constante (14) para a pessoa 13, mas exper sobe 1 por ano e union muda (vale 1 só")
leia("em 1981). Painéis permitem comparar a pessoa com ela mesma: o que muda quando ela entra no sindicato?")
leia("Tudo que é fixo nela (habilidade, por exemplo) fica automaticamente 'constante'. Capítulos 13 e 14.")
c = carregar("crime2")
print(f"\nOutro painel, CRIME2 (Exemplo 1.5): {len(c)} linhas = {len(c) // 2} cidades x 2 anos ({", ".join(str(a) for a in sorted(c.year.unique()))})")
print(c[["year", "crmrte", "polpc", "unem"]].head(4).to_string())
leia("As linhas 0 e 1 são a mesma cidade em 1982 e 1987. crmrte = crimes por mil habitantes; polpc = policiais")
leia("por mil habitantes; unem = desemprego, em %. Aqui não há coluna de identificação: a cidade é dada pela")
leia("posição (cada par de linhas). Em painéis, ordenar por unidade e depois por ano é a convenção.")

# ---------------------------------------------------------------------------
titulo("Lição 1.5. Como descobrir o tipo de uma base com o pandas")


def diagnostico(nome, dados, id_col=None, tempo_col=None):
    if tempo_col is None:
        tipo = "corte transversal (sem coluna de tempo)"
    elif dados[tempo_col].is_unique:
        tipo = "série temporal (um valor por período)"
    elif id_col is not None and dados.duplicated([id_col]).any():
        tipo = "painel (a mesma unidade em vários períodos)"
    else:
        tipo = "cortes agrupados ou painel: veja se há como identificar a unidade"
    print(f"{nome:<10} linhas {len(dados):>5}   tempo: {str(tempo_col):<5}  id: {str(id_col):<5} -> {tipo}")


diagnostico("WAGE1", d)
diagnostico("PRMINWGE", s, tempo_col="year")
diagnostico("HPRICE3", h, tempo_col="year")
diagnostico("WAGEPAN", pn, id_col="nr", tempo_col="year")
leia("Duas perguntas resolvem quase sempre: (1) há uma coluna de tempo? (2) a mesma unidade (pessoa, firma,")
leia("cidade) aparece mais de uma vez? Sem tempo: corte transversal. Tempo sem repetição de período: série")
leia("temporal. Tempo e unidade repetida: painel. Tempo, mas unidades diferentes em cada período: cortes agrupados.")
leia("A HPRICE3 cai no caso ambíguo porque a base não traz um código da casa; a documentação diz que são vendas")
leia("diferentes em cada ano. Sempre leia a descrição: wooldridge.data('hprice3', description=True).")
