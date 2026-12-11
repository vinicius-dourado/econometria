"""Demonstrações didáticas que acompanham o GUIA.md.

Cada bloco ilustra um conceito com os dados do artigo. Rode o script inteiro ou
copie os blocos para um notebook e altere os números para ver o que acontece.
Uso: python codigo/08_licoes.py
"""
import numpy as np
import pandas as pd
import pyfixest as pf
from linearmodels.iv import IV2SLS

from comum import CLUSTER, carregar

df = carregar()
# Para as lições, ficamos só com brancos e negros: a comparação fica mais simples.
d = df[(df.rstd_white == 1) | (df.rstd_black == 1)].copy()
d["negro"] = d.rstd_black
print(f"Amostra das lições: {len(d):,} alunos (brancos e negros)\n")


def titulo(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


# ---------------------------------------------------------------------------
titulo("Lição 1. Uma regressão com uma dummy é uma diferença de médias")
medias = d.groupby("negro").zmathg_2010.mean()
print(f"Média da nota do professor, brancos: {medias[0]:.4f}")
print(f"Média da nota do professor, negros:  {medias[1]:.4f}")
print(f"Diferença (negros - brancos):        {medias[1] - medias[0]:.4f}")
m1 = pf.feols("zmathg_2010 ~ negro", data=d)
print(f"Coeficiente de 'negro' na regressão: {m1.coef()['negro']:.4f}   intercepto: {m1.coef()['Intercept']:.4f}")

# ---------------------------------------------------------------------------
titulo("Lição 2. Viés de variável omitida: a fórmula funciona com os dados")
curta = pf.feols("zmathg_2010 ~ negro", data=d).coef()
longa = pf.feols("zmathg_2010 ~ negro + zscore_mat2010", data=d).coef()
aux = pf.feols("zscore_mat2010 ~ negro", data=d).coef()
print(f"Regressão curta  (sem prova):  negro = {curta['negro']:.4f}")
print(f"Regressão longa  (com prova):  negro = {longa['negro']:.4f}   prova = {longa['zscore_mat2010']:.4f}")
print(f"Regressão auxiliar prova ~ negro:      negro = {aux['negro']:.4f}")
print(f"Viés = efeito da prova x diferença na prova = {longa['zscore_mat2010']:.4f} x {aux['negro']:.4f} = "
      f"{longa['zscore_mat2010'] * aux['negro']:.4f}")
print(f"Curta - longa = {curta['negro'] - longa['negro']:.4f}  (idênticos: é uma identidade algébrica)")

# ---------------------------------------------------------------------------
titulo("Lição 3. Efeito fixo de turma = comparar alunos dentro da mesma turma")
fe = pf.feols("zmathg_2010 ~ negro + zscore_mat2010 | fe_class", data=d).coef()
dm = d[["zmathg_2010", "negro", "zscore_mat2010"]] - d.groupby(CLUSTER)[["zmathg_2010", "negro", "zscore_mat2010"]].transform("mean")
within = pf.feols("zmathg_2010 ~ 0 + negro + zscore_mat2010", data=dm).coef()
print(f"Com efeito fixo (pyfixest):                  negro = {fe['negro']:.4f}")
print(f"MQO nos dados centrados na média da turma:   negro = {within['negro']:.4f}  (mesmo número)")
print(f"Sem efeito fixo (lição 2):                   negro = {longa['negro']:.4f}")

# ---------------------------------------------------------------------------
titulo("Lição 4. O erro-padrão depende de como os erros se correlacionam")
for nome, vcov in [("clássico (homocedástico)", "iid"), ("robusto (White)", "hetero"),
                   ("agrupado por turma", {"CRV1": CLUSTER})]:
    m = pf.feols("zmathg_2010 ~ negro + zscore_mat2010 | fe_class", data=d, vcov=vcov)
    print(f"EP de 'negro', {nome:<26}: {m.se()['negro']:.5f}")

# ---------------------------------------------------------------------------
titulo("Lição 5. Erro de medida na variável explicativa (atenuação)")
rng = np.random.default_rng(42)
print("Somamos ruído artificial à prova cega e reestimamos (com efeito fixo de turma):")
print(f"{'desvio do ruído':>16} | {'coef. prova':>11} | {'coef. negro':>11}")
for sd in [0.0, 0.5, 1.0, 2.0]:
    d["prova_ruidosa"] = d.zscore_mat2010 + rng.normal(0, sd, len(d))
    c = pf.feols("zmathg_2010 ~ negro + prova_ruidosa | fe_class", data=d).coef()
    print(f"{sd:>16.1f} | {c['prova_ruidosa']:>11.4f} | {c['negro']:>11.4f}")
print("Quanto mais ruído, menor o efeito da prova e MAIOR (em módulo) a diferença racial:")
print("a variável 'negro' passa a captar a parte da proficiência que a prova ruidosa não mede.")

# ---------------------------------------------------------------------------
titulo("Lição 6. Variáveis instrumentais: MQ2E feito à mão")
cols = ["zmathg_2010", "negro", "zscore_mat2010", "presarespMAT"]
w = d[cols] - d.groupby(CLUSTER)[cols].transform("mean")  # tira o efeito fixo de turma
w[CLUSTER] = d[CLUSTER].to_numpy()
p1 = pf.feols("zscore_mat2010 ~ 0 + presarespMAT + negro", data=w, vcov={"CRV1": CLUSTER})
print(f"1º estágio: prova 2010 ~ prova anterior + negro. Coef. do instrumento = {p1.coef()['presarespMAT']:.4f}, "
      f"t = {p1.tstat()['presarespMAT']:.1f} (F = t² = {p1.tstat()['presarespMAT'] ** 2:,.0f})")
w["prova_prevista"] = p1.predict()
p2 = pf.feols("zmathg_2010 ~ 0 + prova_prevista + negro", data=w, vcov={"CRV1": CLUSTER})
iv = IV2SLS(w.zmathg_2010, w[["negro"]], w[["zscore_mat2010"]], w[["presarespMAT"]]).fit(
    cov_type="clustered", clusters=w[CLUSTER])
mqo = pf.feols("zmathg_2010 ~ 0 + zscore_mat2010 + negro", data=w, vcov={"CRV1": CLUSTER})
print(f"2º estágio à mão:  prova = {p2.coef()['prova_prevista']:.4f}, negro = {p2.coef()['negro']:.4f} "
      f"(EP {p2.se()['negro']:.5f}, ERRADO)")
print(f"IV2SLS (pacote):   prova = {iv.params['zscore_mat2010']:.4f}, negro = {iv.params['negro']:.4f} "
      f"(EP {iv.std_errors['negro']:.5f}, correto)")
print(f"MQO, para comparar: prova = {mqo.coef()['zscore_mat2010']:.4f}, negro = {mqo.coef()['negro']:.4f}")

# ---------------------------------------------------------------------------
titulo("Lição 7. Modelo de probabilidade linear")
m = pf.feols("proficMAT2010 ~ negro + zscore_mat2010 | fe_class", data=d, vcov={"CRV1": CLUSTER})
print(f"Aprovado (0-100) ~ negro + prova: negro = {m.coef()['negro']:.3f} pontos percentuais "
      f"(EP {m.se()['negro']:.3f}). Taxa média de aprovação: {d.proficMAT2010.mean():.1f}%")

# ---------------------------------------------------------------------------
titulo("Lição 8. Interação: a diferença racial depende de o professor conhecer o aluno?")
d["conhece"] = d.sameteacherM_ever
m = pf.feols("zmathg_2010 ~ negro * conhece + zscore_mat2010 | fe_class", data=d, vcov={"CRV1": CLUSTER})
c = m.coef()
print(f"negro (professor novo):              {c['negro']:.4f}")
print(f"negro x conhece (mudança na diferença): {c['negro:conhece']:.4f}  (EP {m.se()['negro:conhece']:.4f})")
print(f"diferença racial quando conhece:      {c['negro'] + c['negro:conhece']:.4f}")
