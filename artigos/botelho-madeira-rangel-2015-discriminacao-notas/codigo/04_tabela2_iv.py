"""Tabela 2 do artigo: MQO e IV com efeito fixo de turma.

Corresponde às colunas 7 a 11 de `replicate_table1.do`. As notas de 2010 (polinômio
em Matemática, interações com Leitura e Leitura) são instrumentadas pelas notas
do SARESP de anos anteriores e pela nota de Ciências de 2008.
"""
import pandas as pd

from comum import (BEHAV, CHILDDEMOG, CHILDRACE_NW, CONTROLES_COMPLETOS, PARENT_SES, PG,
                   RESULTADOS, carregar, efeito_marginal_prof, fmt, instrumentos, iv_fe_gmm,
                   ols_fe, scores)

# coluna: (variável dependente, ordem do polinômio, IV?, negro publicado, proficiência publicada, J publicado)
COLUNAS = {
    3: ("zmathg_2010", 4, False, -0.040, 0.099, None),
    4: ("zmathg_2010", 4, True, -0.020, 0.526, 0.694),
    5: ("zmathg_2010", 3, True, -0.020, 0.498, 0.672),
    6: ("proficMAT2010", 3, True, -0.568, 4.209, 0.396),
    7: ("abvmedMAT2010", 3, True, -1.137, 28.776, 1.032),
}
TESTES = {
    "Características da criança": CHILDDEMOG,
    "Nota passada em Matemática": PG,
    "Contexto familiar": PARENT_SES,
    "Comportamento": BEHAV,
}

df = carregar()
linhas = []
for col, (y, ordem, iv, b_pub, me_pub, j_pub) in COLUNAS.items():
    S = scores(ordem)
    if iv:
        r = iv_fe_gmm(df, y, CONTROLES_COMPLETOS + CHILDRACE_NW, S, instrumentos(ordem))
    else:
        r = ols_fe(df, y, S + CONTROLES_COMPLETOS + CHILDRACE_NW)
    me, me_se = efeito_marginal_prof(r, df, ordem)
    linha = {
        "coluna": col,
        "dependente": y,
        "estimador": "IV-FE (GMM)" if iv else "MQO-FE",
        "negro": fmt(r.coef["rstd_black"], r.se("rstd_black")),
        "negro_publicado": b_pub,
        "prof_mat": fmt(me, me_se),
        "prof_mat_publicado": me_pub,
        "J de Hansen": f"{r.j_stat:.3f} [{r.j_pval:.4f}]" if iv else "",
        "J_publicado": j_pub,
    }
    for nome, vars_ in TESTES.items():
        f, p = r.teste_conjunto(vars_)
        linha[f"{r.estat_teste}: {nome}"] = f"{f:,.2f} [{p:.2f}]"
    f, p = r.teste_conjunto(S)
    linha[f"{r.estat_teste}: Desempenho nos testes"] = f"{f:,.2f} [{p:.2f}]"
    linha["N"] = r.nobs
    linhas.append(linha)
    print(f"coluna {col} pronta", flush=True)

tab = pd.DataFrame(linhas).set_index("coluna").T
print(tab.to_string())
RESULTADOS.mkdir(exist_ok=True)
tab.to_csv(RESULTADOS / "tabela2_iv.csv")
