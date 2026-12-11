"""Tabela 1 do artigo: diferenciais raciais nas notas de Matemática (z-score), MQO.

Corresponde às colunas 1 a 7 de `replicate_table1.do`.
"""
import pandas as pd

from comum import (BEHAV, CHILDDEMOG, CHILDRACE_NW, PARENT_SES, PG, ALTSCORES, RESULTADOS,
                   carregar, efeito_marginal_prof, fmt, ols_fe, scores)

# Valores publicados (coeficiente de Negro, efeito marginal da proficiência)
PUBLICADO = {
    2: (-0.338, None), 3: (-0.296, None), 4: (-0.094, 0.208),
    5: (-0.045, 0.113), 6: (-0.043, 0.111), 7: (-0.040, 0.099),
}

df = carregar()
y = "zmathg_2010"
S4 = scores(4)
especificacoes = {
    3: [],
    4: S4 + CHILDDEMOG,
    5: S4 + CHILDDEMOG + PG,
    6: S4 + CHILDDEMOG + PG + PARENT_SES,
    7: S4 + CHILDDEMOG + PG + ALTSCORES + PARENT_SES + BEHAV,
}
testes = {
    "Características da criança": CHILDDEMOG,
    "Desempenho nos testes": S4,
    "Nota passada em Matemática": PG,
    "Contexto familiar": PARENT_SES,
    "Comportamento": BEHAV,
}

linhas = []
# Coluna 1: médias por raça
c1 = ols_fe(df, y, ["rstd_white"] + CHILDRACE_NW, fe=False, const=False)
print(f"(1) Médias: brancos {c1.coef['rstd_white']:.3f}, negros {c1.coef['rstd_black']:.3f}  [publicado 0,10 e -0,24]")

# Coluna 2: diferença bruta
res = {2: ols_fe(df, y, CHILDRACE_NW, fe=False)}
for col, x in especificacoes.items():
    res[col] = ols_fe(df, y, x + CHILDRACE_NW)

for col, r in res.items():
    b, se = r.coef["rstd_black"], r.se("rstd_black")
    linha = {"coluna": col, "negro": fmt(b, se), "negro_publicado": PUBLICADO[col][0]}
    if col >= 4:
        me, me_se = efeito_marginal_prof(r, df, 4)
        linha |= {"prof_mat": fmt(me, me_se), "prof_mat_publicado": PUBLICADO[col][1]}
        for nome, vars_ in testes.items():
            if all(v in r.coef.index for v in vars_ if v in df.columns) and set(vars_) & set(especificacoes[col]):
                f, p = r.teste_conjunto(vars_)
                linha[f"F: {nome}"] = f"{f:,.2f} [{p:.2f}]"
    linha["N"] = r.nobs
    linha["turmas"] = r.nclusters
    linhas.append(linha)

tab = pd.DataFrame(linhas).set_index("coluna").T
print(tab.to_string())
RESULTADOS.mkdir(exist_ok=True)
tab.to_csv(RESULTADOS / "tabela1_mqo.csv")
