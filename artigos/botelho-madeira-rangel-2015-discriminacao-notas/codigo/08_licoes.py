"""Demonstrações didáticas que acompanham o GUIA.md.

Cada lição imprime os números e, logo abaixo, uma frase dizendo o que eles
significam. Rode o script inteiro ou copie as lições para um notebook e altere os
valores para ver o que acontece.

Uso: python codigo/08_licoes.py
"""
import numpy as np
import pyfixest as pf
from linearmodels.iv import IV2SLS

from comum import CLUSTER, carregar

# A nota do professor vem na base como z-score, mas ela é, na origem, um número
# inteiro de 0 a 10. Cada ponto na nota equivale a 0,5961 no z-score (o z-score
# vale -3,562 para nota 0). Com isso, convertemos qualquer resultado em "pontos
# na nota de 0 a 10", que é mais fácil de imaginar.
PASSO = 0.5961
Z_NOTA_ZERO = -3.562


def pontos(z: float) -> float:
    """Converte uma diferença em desvios-padrão da nota em pontos na escala 0 a 10."""
    return z / PASSO


df = carregar()
# Para as lições, ficamos só com brancos e negros: a comparação fica mais simples.
d = df[(df.rstd_white == 1) | (df.rstd_black == 1)].copy()
d["negro"] = d.rstd_black
d["nota"] = ((d.zmathg_2010 - Z_NOTA_ZERO) / PASSO).round()


def titulo(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def leia(texto):
    print("  -> " + texto)


# ---------------------------------------------------------------------------
titulo("Lição 0. Conhecendo a variável que queremos explicar")
print(f"Alunos na amostra das lições: {len(d):,} ({int(d.negro.sum()):,} negros e {int((1 - d.negro).sum()):,} brancos)")
print("Quantos alunos tiraram cada nota de Matemática (0 a 10):")
contagem = d.nota.value_counts().sort_index()
for n, c in contagem.items():
    print(f"  nota {int(n):>2}: {c:>7,} alunos  {'#' * int(60 * c / contagem.max())}")
print(f"Média da nota: {d.nota.mean():.2f}   desvio-padrão: {d.nota.std():.2f} pontos")
leia("A nota mais comum é 5, a mínima para passar de ano. O desvio-padrão de 1,7 ponto mede")
leia("o quanto as notas costumam se afastar da média. Um 'desvio-padrão' (DP) da nota ≈ 1,7 ponto.")

# ---------------------------------------------------------------------------
titulo("Lição 1. Uma regressão com uma dummy é uma diferença de médias")
medias = d.groupby("negro").nota.mean()
print(f"Média da nota, brancos: {medias[0]:.3f} pontos")
print(f"Média da nota, negros:  {medias[1]:.3f} pontos")
print(f"Diferença:              {medias[1] - medias[0]:.3f} pontos")
m1 = pf.feols("zmathg_2010 ~ negro", data=d, vcov={"CRV1": CLUSTER})
b, se = m1.coef()["negro"], m1.se()["negro"]
print(f"\nRegressão: nota_z = intercepto + coef x negro")
print(f"  intercepto = {m1.coef()['Intercept']:.4f}   coef. de negro = {b:.4f}   erro-padrão = {se:.4f}")
leia(f"Em z-score, a diferença é {b:.3f} DP. Convertendo: {b:.3f} / {PASSO} = {pontos(b):.3f} ponto na nota 0-10.")
leia("É a mesma diferença de médias calculada acima: a regressão com uma dummy só compara médias.")
leia(f"Intervalo de confiança de 95%: de {b - 1.96 * se:.3f} a {b + 1.96 * se:.3f} DP.")

# ---------------------------------------------------------------------------
titulo("Lição 2. Viés de variável omitida: a fórmula funciona com os dados")
curta = pf.feols("zmathg_2010 ~ negro", data=d).coef()
longa = pf.feols("zmathg_2010 ~ negro + zscore_mat2010", data=d).coef()
aux = pf.feols("zscore_mat2010 ~ negro", data=d).coef()
print(f"(a) nota ~ negro                 : coef. de negro = {curta['negro']:.4f}")
print(f"(b) nota ~ negro + prova cega    : coef. de negro = {longa['negro']:.4f}, coef. da prova = {longa['zscore_mat2010']:.4f}")
print(f"(c) prova cega ~ negro           : coef. de negro = {aux['negro']:.4f}")
vies = longa["zscore_mat2010"] * aux["negro"]
leia(f"(a) Sem olhar a prova, negros têm nota {abs(pontos(curta['negro'])):.2f} ponto menor que brancos.")
leia(f"(b) Comparando alunos com a MESMA nota na prova cega, a diferença cai para {abs(pontos(longa['negro'])):.2f} ponto.")
leia(f"    E cada 1 DP a mais na prova cega aumenta a nota do professor em {pontos(longa['zscore_mat2010']):.2f} ponto.")
leia(f"(c) Negros têm, em média, {abs(aux['negro']):.2f} DP a menos na prova cega.")
leia(f"Fórmula do viés: {longa['zscore_mat2010']:.4f} x ({aux['negro']:.4f}) = {vies:.4f}, igual a (a) - (b) = {curta['negro'] - longa['negro']:.4f}.")
leia(f"Ou seja, {100 * vies / curta['negro']:.0f}% da diferença bruta se explica pela diferença na prova cega.")

# ---------------------------------------------------------------------------
titulo("Lição 3. Efeito fixo de turma = comparar alunos dentro da mesma turma")
fe = pf.feols("zmathg_2010 ~ negro + zscore_mat2010 | fe_class", data=d).coef()
cols = ["zmathg_2010", "negro", "zscore_mat2010"]
dm = d[cols] - d.groupby(CLUSTER)[cols].transform("mean")
within = pf.feols("zmathg_2010 ~ 0 + negro + zscore_mat2010", data=dm).coef()
print(f"Com efeito fixo de turma:                       coef. de negro = {fe['negro']:.4f}")
print(f"Sem efeito fixo, dados centrados na turma:      coef. de negro = {within['negro']:.4f}")
print(f"Sem efeito fixo, dados originais (lição 2b):    coef. de negro = {longa['negro']:.4f}")
leia("As duas primeiras linhas são iguais: 'efeito fixo' é o mesmo que medir cada aluno em relação à média da sua turma.")
leia(f"Comparando só colegas de turma, a diferença é {pontos(fe['negro']):.3f} ponto, quase a mesma de antes ({pontos(longa['negro']):.3f}).")
leia("Logo, a diferença racial não vem de alunos negros estarem em turmas com professores mais rigorosos.")

# ---------------------------------------------------------------------------
titulo("Lição 4. O erro-padrão depende de como os erros se correlacionam")
for nome, vcov in [("clássico", "iid"), ("robusto (White)", "hetero"), ("agrupado por turma", {"CRV1": CLUSTER})]:
    m = pf.feols("zmathg_2010 ~ negro + zscore_mat2010 | fe_class", data=d, vcov=vcov)
    b, se = m.coef()["negro"], m.se()["negro"]
    print(f"EP {nome:<20}: {se:.5f}   estatística t = {b / se:6.1f}   IC 95% = [{b - 1.96 * se:.4f}, {b + 1.96 * se:.4f}]")
leia("O coeficiente é o mesmo nas três linhas; só muda a medida de incerteza em volta dele.")
leia("t = coeficiente / erro-padrão. Com |t| > 1,96, rejeitamos 'efeito zero' com 95% de confiança. Aqui t ≈ -33.")

# ---------------------------------------------------------------------------
titulo("Lição 5. Erro de medida na variável explicativa (atenuação)")
rng = np.random.default_rng(42)
print("Somamos ruído artificial à prova cega e reestimamos (com efeito fixo de turma):")
print(f"{'tamanho do ruído (DP)':>22} | {'coef. prova':>11} | {'coef. negro':>11} | {'negro em pontos':>15}")
for sd in [0.0, 0.5, 1.0, 2.0]:
    d["prova_ruidosa"] = d.zscore_mat2010 + rng.normal(0, sd, len(d))
    c = pf.feols("zmathg_2010 ~ negro + prova_ruidosa | fe_class", data=d).coef()
    print(f"{sd:>22.1f} | {c['prova_ruidosa']:>11.4f} | {c['negro']:>11.4f} | {pontos(c['negro']):>15.3f}")
leia("Quanto pior a medida da prova, menos ela parece importar (coluna 2 cai) e maior parece a")
leia("diferença racial (coluna 3 cresce): 'negro' passa a captar a proficiência que a prova ruidosa não mede.")

# ---------------------------------------------------------------------------
titulo("Lição 6. Variáveis instrumentais: MQ2E feito à mão")
cols = ["zmathg_2010", "negro", "zscore_mat2010", "presarespMAT"]
w = d[cols] - d.groupby(CLUSTER)[cols].transform("mean")  # tira o efeito fixo de turma
w[CLUSTER] = d[CLUSTER].to_numpy()
p1 = pf.feols("zscore_mat2010 ~ 0 + presarespMAT + negro", data=w, vcov={"CRV1": CLUSTER})
t1 = p1.tstat()["presarespMAT"]
print(f"1º estágio (prova 2010 ~ prova anterior + negro): coef. do instrumento = {p1.coef()['presarespMAT']:.4f}, "
      f"t = {t1:.1f}, F = t² = {t1 ** 2:,.0f}")
w["prova_prevista"] = p1.predict()
p2 = pf.feols("zmathg_2010 ~ 0 + prova_prevista + negro", data=w, vcov={"CRV1": CLUSTER})
iv = IV2SLS(w.zmathg_2010, w[["negro"]], w[["zscore_mat2010"]], w[["presarespMAT"]]).fit(
    cov_type="clustered", clusters=w[CLUSTER])
mqo = pf.feols("zmathg_2010 ~ 0 + zscore_mat2010 + negro", data=w, vcov={"CRV1": CLUSTER})
print(f"2º estágio à mão:   coef. prova = {p2.coef()['prova_prevista']:.4f}, coef. negro = {p2.coef()['negro']:.4f}, "
      f"EP negro = {p2.se()['negro']:.5f} (ERRADO)")
print(f"IV2SLS (pacote):    coef. prova = {iv.params['zscore_mat2010']:.4f}, coef. negro = {iv.params['negro']:.4f}, "
      f"EP negro = {iv.std_errors['negro']:.5f} (correto)")
print(f"MQO, para comparar: coef. prova = {mqo.coef()['zscore_mat2010']:.4f}, coef. negro = {mqo.coef()['negro']:.4f}")
leia("1º estágio: 1 ponto a mais na prova anterior (escala 0-500) prevê +0,0135 DP na prova de 2010.")
leia("   Um F de dezenas de milhares indica um instrumento muito forte (a regra prática pede F > 10).")
leia(f"Com IV, a diferença racial cai de {pontos(mqo.coef()['negro']):.3f} para {pontos(iv.params['negro']):.3f} ponto: "
     "metade do que o MQO mostrava era erro de medida.")

# ---------------------------------------------------------------------------
titulo("Lição 7. Modelo de probabilidade linear")
m = pf.feols("proficMAT2010 ~ negro + zscore_mat2010 | fe_class", data=d, vcov={"CRV1": CLUSTER})
reprov_negros = 100 - d.loc[d.negro == 1, "proficMAT2010"].mean()
print(f"aprovado (0 ou 100) ~ negro + prova: coef. de negro = {m.coef()['negro']:.3f}  (EP {m.se()['negro']:.3f})")
leia(f"Com a mesma prova cega, a chance de um aluno negro ser aprovado é {abs(m.coef()['negro']):.1f} pontos percentuais menor.")
leia(f"Para comparar: {reprov_negros:.1f}% dos alunos negros são reprovados.")

# ---------------------------------------------------------------------------
titulo("Lição 8. Interação: a diferença racial depende de o professor conhecer o aluno?")
d["conhece"] = d.sameteacherM_ever
m = pf.feols("zmathg_2010 ~ negro * conhece + zscore_mat2010 | fe_class", data=d, vcov={"CRV1": CLUSTER})
c, s = m.coef(), m.se()
print(f"coef. de negro                  = {c['negro']:.4f}  (EP {s['negro']:.4f})")
print(f"coef. de negro x conhece        = {c['negro:conhece']:.4f}  (EP {s['negro:conhece']:.4f})")
print(f"diferença quando já conhece     = {c['negro'] + c['negro:conhece']:.4f}")
leia(f"Professor que NÃO conhece o aluno: diferença de {pontos(c['negro']):.3f} ponto.")
leia(f"Professor que já conhece: {c['negro']:.4f} + {c['negro:conhece']:.4f} = {c['negro'] + c['negro:conhece']:.4f} DP.")
leia(f"A interação ({c['negro:conhece']:.4f}) é a mudança na diferença. Com |t| = {abs(c['negro:conhece'] / s['negro:conhece']):.1f} < 1,96,")
leia("não dá para dizer que ela é diferente de zero neste modelo simples. O artigo, com o modelo completo")
leia("e IV, encontra uma diferença de -0,019, significativa a 10%.")
