"""Tabela 3 do artigo: modelo IV completo por subgrupos de professores.

Corresponde a `replicate_table2.do`.
"""
import pandas as pd

from comum import (CHILDRACE_NW, CONTROLES_COMPLETOS, RESULTADOS, carregar,
                   efeito_marginal_prof, fmt, instrumentos, iv_fe_gmm, scores)

# nome: (filtro, negro publicado, proficiência publicada, J publicado, turmas, alunos)
SUBAMOSTRAS = {
    "Amostra completa": (None, -0.020, 0.498, 0.672, 10614, 277444),
    "Professores que responderam ao questionário": ("trespondingQ == 1", -0.019, 0.484, 1.321, 8925, 233750),
    "Professor objetivo": ("trespondingQ == 1 & objective == 1", -0.023, 0.461, 0.118, 3305, 86485),
    "Professor subjetivo": ("trespondingQ == 1 & subjective == 1", -0.021, 0.446, 0.369, 6548, 171727),
    "Professor branco": ("trespondingQ == 1 & twhite == 1", -0.020, 0.499, 2.189, 7153, 187717),
    "Professor negro/pardo": ("trespondingQ == 1 & tblack == 1", -0.016, 0.412, 0.132, 1772, 46031),
    "Professor mais velho": ("trespondingQ == 1 & t_old_M10 == 1", -0.021, 0.446, 0.976, 5775, 151377),
    "Professor mais jovem": ("trespondingQ == 1 & t_young_M10 == 1", -0.014, 0.557, 0.636, 3150, 82373),
    "Professor há mais tempo na escola": ("trespondingQ == 1 & tq_latetenure_M10 == 1", -0.011, 0.521, 0.095, 6078, 160261),
    "Professor há menos tempo na escola": ("trespondingQ == 1 & tq_earlytenure_M10 == 1", -0.036, 0.367, 1.925, 2894, 74673),
}

df = carregar()
linhas = []
for nome, (filtro, b_pub, me_pub, j_pub, t_pub, n_pub) in SUBAMOSTRAS.items():
    d = df if filtro is None else df.query(filtro)
    r = iv_fe_gmm(d, "zmathg_2010", CONTROLES_COMPLETOS + CHILDRACE_NW, scores(3), instrumentos(3))
    # Efeito marginal avaliado nas médias da amostra completa, como no artigo
    me, me_se = efeito_marginal_prof(r, df, 3)
    linhas.append({
        "subamostra": nome,
        "negro": fmt(r.coef["rstd_black"], r.se("rstd_black")),
        "negro_pub": b_pub,
        "prof_mat": fmt(me, me_se),
        "prof_mat_pub": me_pub,
        "J": round(r.j_stat, 3),
        "J_pub": j_pub,
        "turmas": r.nclusters,
        "turmas_pub": t_pub,
        "alunos": r.nobs,
        "alunos_pub": n_pub,
    })
    print(f"{nome} pronta", flush=True)

tab = pd.DataFrame(linhas).set_index("subamostra")
print(tab.to_string())
RESULTADOS.mkdir(exist_ok=True)
tab.to_csv(RESULTADOS / "tabela3_subamostras.csv")
