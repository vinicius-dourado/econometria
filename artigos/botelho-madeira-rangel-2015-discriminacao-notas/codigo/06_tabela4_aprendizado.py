"""Tabela 4 do artigo: aprendizado do professor sobre o aluno (Altonji e Pierret, 2001).

Corresponde a `replicate_table3.do`. Raça, sexo e notas (e os instrumentos) são
interagidos com um indicador de que o professor já conhecia o aluno (ST2) e com
seu complemento (NST2).
- Painel A: professor de Matemática de 2010 já deu aula ao aluno antes de 2010.
- Painel B (falsificação): o mesmo para o professor de Português.
- Painel C (falsificação): professor de Matemática de 2010 dará aula ao aluno em 2011.
"""
import pandas as pd

from comum import (ALTSCORES, BEHAV, PARENT_SES, PG, RESULTADOS, carregar,
                   efeito_marginal_prof, fmt, instrumentos, iv_fe_gmm, scores)

PAINEIS = {
    "A": ("sameteacherM_ever", "M"),
    "B": ("sameteacherL_ever", "L"),
    "C": ("sameteacherM_future", "F"),
}
# painel: (negro multi-ano, negro 1º ano, diferença, prof multi, prof 1º ano, diferença)
PUBLICADO = {
    "A": (-0.005, -0.024, -0.019, 0.603, 0.461, -0.142),
    "B": (-0.020, -0.021, -0.001, 0.494, 0.500, 0.006),
    "C": (-0.024, -0.019, 0.005, 0.546, 0.484, -0.062),
}
INTERAGIR_EXOG = ["rstd_brown", "rstd_black", "rstd_othrace", "mstd_boy"]

df = carregar()
linhas = []
for painel, (ind, s) in PAINEIS.items():
    d = df.copy()
    endog_base, instr_base = scores(3), instrumentos(3)
    novas = {}
    for v in INTERAGIR_EXOG + endog_base + instr_base:
        novas[f"ST2{v}{s}"] = d[v] * d[ind]
        novas[f"NST2{v}{s}"] = d[v] * (1 - d[ind])
    d = pd.concat([d, pd.DataFrame(novas)], axis=1)
    exog = ([ind] + [f"ST2{v}{s}" for v in INTERAGIR_EXOG] + [f"NST2{v}{s}" for v in INTERAGIR_EXOG]
            + ["rstd_age", "rstd_age_sq"] + PG + ALTSCORES + PARENT_SES + BEHAV)
    endog = [f"ST2{v}{s}" for v in endog_base] + [f"NST2{v}{s}" for v in endog_base]
    instr = [f"ST2{v}{s}" for v in instr_base] + [f"NST2{v}{s}" for v in instr_base]
    r = iv_fe_gmm(d, "zmathg_2010", exog, endog, instr)

    b1 = (r.coef[f"ST2rstd_black{s}"], r.se(f"ST2rstd_black{s}"))
    b2 = (r.coef[f"NST2rstd_black{s}"], r.se(f"NST2rstd_black{s}"))
    bd = r.combinacao({f"NST2rstd_black{s}": 1, f"ST2rstd_black{s}": -1})
    m1 = efeito_marginal_prof(r, d, 3, ("ST2", s))
    m2 = efeito_marginal_prof(r, d, 3, ("NST2", s))
    # Diferença dos efeitos marginais: combinação com pesos opostos
    me_pesos = {}
    z = d.loc[d.rstd_black == 1, "zscore_mat2010"].mean()
    lp = d.zscore_lp2010.mean()
    for k, p in enumerate(["", "_sq", "_3"], start=1):
        w = k * z ** (k - 1)
        for pre, sinal in (("NST2", 1), ("ST2", -1)):
            me_pesos[f"{pre}zscore_mat2010{p}{s}"] = sinal * w
            me_pesos[f"{pre}interzscore_mat2010{p}{s}"] = sinal * w * lp
    md = r.combinacao(me_pesos)
    pub = PUBLICADO[painel]
    linhas += [
        {"painel": painel, "linha": "negro", "(1) multi-ano": fmt(*b1), "(2) 1º ano": fmt(*b2), "(3) = (2)-(1)": fmt(*bd),
         "publicado (1)": pub[0], "publicado (2)": pub[1], "publicado (3)": pub[2]},
        {"painel": painel, "linha": "prof_mat", "(1) multi-ano": fmt(*m1), "(2) 1º ano": fmt(*m2), "(3) = (2)-(1)": fmt(*md),
         "publicado (1)": pub[3], "publicado (2)": pub[4], "publicado (3)": pub[5]},
    ]
    print(f"painel {painel} pronto", flush=True)

tab = pd.DataFrame(linhas).set_index(["painel", "linha"])
print(tab.to_string())
RESULTADOS.mkdir(exist_ok=True)
tab.to_csv(RESULTADOS / "tabela4_aprendizado.csv")
