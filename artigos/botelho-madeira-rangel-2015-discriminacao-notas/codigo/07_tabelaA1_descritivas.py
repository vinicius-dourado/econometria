"""Tabela A1 do artigo: médias de brancos e negros e diferenças (sem e com efeito fixo de turma).

Corresponde a `replicate_tableA1.do`.
"""
import pandas as pd

from comum import CHILDRACE_NW, RESULTADOS, carregar, fmt, ols_fe

# variável: (descrição, diferença publicada (3), diferença com EF publicada (4))
VARIAVEIS = {
    "zmathg_2010": ("Nota do professor em Matemática 2010 (z)", -0.338, -0.296),
    "proficMAT2010": ("Aprovado em Matemática 2010 (0-100)", -5.246, -4.922),
    "abvmedMAT2010": ("Acima da mediana da turma 2010 (0-100)", -13.486, -13.510),
    "pastMATgrade": ("Nota do professor em Matemática 2009 (z)", -0.346, -0.301),
    "zscore_mat2010": ("Prova cega de Matemática 2010 (z)", -0.354, -0.249),
    "zscore_lp2010": ("Prova cega de Leitura 2010 (z)", -0.445, -0.343),
    "presarespMAT": ("Prova cega anterior de Matemática (0-500)", -15.756, -11.521),
    "presarespLPT": ("Prova cega anterior de Leitura (0-500)", -18.435, -14.018),
    "profic_cien2008": ("Prova cega de Ciências 2008 (0-500)", -21.965, -16.501),
    "mstd_boy": ("Menino", 0.135, 0.134),
    "rstd_age": ("Idade em meses (centrada)", 0.138, 0.128),
    "pq_momnoschool": ("Mãe sem escolaridade", 0.015, 0.013),
    "pq_momchs": ("Mãe com ensino médio", -0.051, -0.037),
    "pq_momincoll": ("Mãe com superior incompleto", -0.006, -0.003),
    "pq_momccoll": ("Mãe com superior completo", -0.014, -0.008),
    "pq_homeown": ("Casa própria", -0.035, -0.030),
    "nr_autos": ("Carros no domicílio", -0.177, -0.119),
    "nr_wcs": ("Banheiros no domicílio", -0.171, -0.111),
    "repeat2010": ("Repetiu o 8º ano em 2009", 0.008, 0.006),
    "pq_goodbehavior": ("Bom comportamento (pais)", -0.110, -0.092),
    "pq_badbehavior": ("Mau comportamento (pais)", 0.028, 0.027),
    "pq_higheffort": ("Muito esforço (pais)", -0.026, -0.023),
    "pq_loweffort": ("Pouco esforço (pais)", 0.028, 0.024),
    "pq_interestlvl": ("Interesse pela escola, 0-10 (pais)", -0.576, -0.391),
    "nb1_EFI2010": ("Nota de Ed. Física, 1º bimestre (z)", -0.176, -0.086),
    "nb2_EFI2010": ("Nota de Ed. Física, 2º bimestre (z)", -0.179, -0.089),
    "pfb1_LPT2010": ("Frequência em Português, 1º bimestre", -1.066, -0.528),
    "pfb2_LPT2010": ("Frequência em Português, 2º bimestre", -1.220, -0.714),
    "sq_nskipclasses": ("Não falta às aulas (aluno)", -0.053, -0.031),
    "sq_procastinate": ("Não atrasa a lição de casa (aluno)", -0.067, -0.054),
    "sq_MATolymp": ("Participou da olimpíada de Matemática", -0.075, -0.045),
}

df = carregar()
linhas = []
for var, (desc, d_pub, dfe_pub) in VARIAVEIS.items():
    medias = ols_fe(df, var, ["rstd_white"] + CHILDRACE_NW, fe=False, const=False)
    gap = ols_fe(df, var, CHILDRACE_NW, fe=False)
    gap_fe = ols_fe(df, var, CHILDRACE_NW)
    linhas.append({
        "variável": desc,
        "(1) brancos": fmt(medias.coef["rstd_white"], medias.se("rstd_white")),
        "(2) negros": fmt(medias.coef["rstd_black"], medias.se("rstd_black")),
        "(3) diferença": fmt(gap.coef["rstd_black"], gap.se("rstd_black")),
        "(3) publicado": d_pub,
        "(4) diferença com EF": fmt(gap_fe.coef["rstd_black"], gap_fe.se("rstd_black")),
        "(4) publicado": dfe_pub,
    })

tab = pd.DataFrame(linhas).set_index("variável")
pd.set_option("display.width", 250)
print(tab.to_string())
RESULTADOS.mkdir(exist_ok=True)
tab.to_csv(RESULTADOS / "tabelaA1_descritivas.csv")
