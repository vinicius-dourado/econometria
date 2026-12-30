"""Passo 4: réplica do modelo de Heckman em dois estágios de Graton, Bonacim e Sakurai (2020).

1º estágio (Tabela 2): probit, uma linha por emenda, por legislatura. y = 1 se a emenda é singular.
2º estágio (Tabela 3): efeitos aleatórios, uma linha por deputado e ano. y = ln(valor liquidado das singulares).
Tabela 4: o mesmo sem a razão de Mills, com y = número de emendas liquidadas.
Saídas: resultados/tab2_probit.md, tab3_principal.md, tab4_sem_correcao.md e dados/mills.parquet.
"""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.panel import PanelOLS, PooledOLS, RandomEffects
from scipy.stats import chi2, norm

from comum import DADOS, INSUMOS, RESULTADOS, br

warnings.filterwarnings("ignore")
ANOS_ARTIGO = range(2002, 2018)
Z = ["min_part_col", "municipio", "urbanismo", "lazer", "saude"]
ROT = {"min_part_col": "Ministério, partido e coligação", "municipio": "Emenda para município", "urbanismo": "Emenda de urbanismo",
       "lazer": "Emenda de lazer", "saude": "Emenda de saúde", "apoio_t1": "Votos com o governo no ano anterior (0 a 1)",
       "prop_liq": "Proporção liquidada", "comissao": "Presidente ou vice de comissão", "esquerda": "Partido de esquerda",
       "coligacao": "Partido da coligação", "prop_min_col": "Proporção em ministérios da coligação",
       "prop_municipio": "Proporção para municípios", "mills": "Razão inversa de Mills", "const": "Constante"}
ARTIGO2 = {"min_part_col": [.212, .256, .212, .461, .360], "municipio": [1.863, 1.823, 1.683, 1.535, 1.791],
           "urbanismo": [-.404, -.669, -.594, -.314, -.387], "lazer": [.349, .083, -.164, -.131, -.239],
           "saude": [-.116, -.464, -.380, -.957, -.586], "N": [26925, 33833, 38310, 42754, 27413], "R2": [.328, .361, .279, .274, .302]}
ARTIGO3 = {"apoio_t1": (.268, .088), "prop_liq": (2.599, 0), "comissao": (-.002, .966), "esquerda": (.203, 0), "coligacao": (-.160, 0),
           "prop_min_col": (.036, .702), "prop_municipio": (.538, 0), "mills": (-.538, 0), "const": (12.130, 0)}
ARTIGO4 = {"apoio_t1": (.157, .819), "prop_liq": (1.567, 0), "comissao": (.182, .392), "esquerda": (1.045, 0), "coligacao": (-.011, .950),
           "prop_min_col": (.465, .249), "prop_municipio": (12.304, 0), "const": (.952, .073)}


def probit(e):
    """Probit com dummies de UF. Devolve o resultado e a probabilidade prevista de cada emenda."""
    uf = pd.get_dummies(e.SGL_UF, drop_first=True).astype(float)
    ok = [c for c in uf if e.singular[uf[c] == 1].nunique() == 2]
    X = sm.add_constant(pd.concat([e[Z].astype(float), uf[ok]], axis=1))
    r = sm.Probit(e.singular.astype(float), X).fit(disp=0, method="newton", maxiter=100)
    return r, r.predict(X)


def p_txt(p):
    return "<0,001" if p < 0.001 else br(p)


def preparar(P, sufixo):
    """Base do 2º estágio. sufixo 's': todas as singulares (como no artigo); 'e': só linhas exatas."""
    x = P.copy()
    x["liq"], x["valor"] = x[f"liq_{sufixo}"], x[f"valor_{sufixo}"]
    x["prop_liq"] = x.liq / x.valor.where(x.valor > 0)
    x["ln_liq"] = np.log(x.liq.where(x.liq > 0))
    x["ln_valor"] = np.log(x.valor.where(x.valor > 0))
    x["n_liq"] = x[f"n_liq_{sufixo}"].fillna(0).where(x[f"n_{sufixo}"].notna())
    x["id"] = x.deputado_id.astype(int)
    return x


def painel(x, y, xs, modelo="re"):
    """Regressão de painel com dummies de ano e erros agrupados por deputado."""
    c = x.dropna(subset=[y] + xs)
    ano = pd.get_dummies(c.ano, prefix="ano", drop_first=True).astype(float)
    X = pd.concat([pd.Series(1.0, c.index, name="const"), c[xs].astype(float), ano], axis=1)
    i = pd.MultiIndex.from_arrays([c.id, c.ano])
    X.index, Y = i, pd.Series(c[y].to_numpy(float), i, name=y)
    if modelo == "ef":
        return PanelOLS(Y, X, entity_effects=True, drop_absorbed=True).fit(cov_type="clustered", cluster_entity=True)
    return {"re": RandomEffects, "mqo": PooledOLS}[modelo](Y, X).fit(cov_type="clustered", cluster_entity=True)


def tabela(res, linhas, titulo, artigo=None):
    cab = "| Variável |" + (" Artigo: coef. (p) |" if artigo else "") + "".join(f" {n} |" for n in res)
    out = [f"### {titulo}", "", cab, "|---|" + "---|" * (len(res) + bool(artigo))]
    for v in linhas:
        l = f"| {ROT[v]} |"
        if artigo:
            l += f" {br(artigo[v][0])} ({p_txt(artigo[v][1])}) |" if v in artigo else " |"
        for r in res.values():
            l += f" {br(r.params[v])} ({p_txt(r.pvalues[v])}) |" if v in r.params else " |"
        out.append(l)
    n0, r0 = {"3": ("2.718", "0,428"), "4": ("2.948", "0,499")}.get(titulo[7], ("", ""))
    out.append("| Observações |" + (f" {n0} |" if artigo else "") + "".join(f" {int(r.nobs):,} |".replace(",", ".") for r in res.values()))
    out.append("| R² |" + (f" {r0} |" if artigo else "") + "".join(f" {br(r.rsquared)} |" for r in res.values()))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    e = pd.read_parquet(DADOS / "estagio1.parquet")
    e = e[e.SGL_UF.notna()].copy()
    # ------------------------------------------------------------- Tabela 2
    prob, regs = [], {}
    for leg, g in e.groupby("leg"):
        r, p = probit(g)
        regs[leg] = r
        prob.append(p)
    e["p"] = pd.concat(prob)
    L = ["### Tabela 2: probit do 1º estágio (y = 1 se a emenda é singular). Artigo / nossa réplica", "",
         "| Variável | 51ª | 52ª | 53ª | 54ª | 55ª | 56ª (nova) |", "|---|---|---|---|---|---|---|"]
    # a 55ª do artigo vai só até 2017
    r55, _ = probit(e[(e.leg == 55) & (e.ano <= 2017)])
    usar = {51: regs[51], 52: regs[52], 53: regs[53], 54: regs[54], 55: r55}
    for v in Z:
        L.append(f"| {ROT[v]} |" + "".join(f" {br(ARTIGO2[v][i])} / {br(r.params[v])}{'' if r.pvalues[v] < .05 else ' (n.s.)'} |" for i, r in enumerate(usar.values()))
                 + (" n/d |" if v == "min_part_col" else f" {br(regs[56].params[v])}{'' if regs[56].pvalues[v] < .05 else ' (n.s.)'} |"))
    mil = lambda n: f"{int(n):,}".replace(",", ".")
    L.append("| Emendas |" + "".join(f" {mil(ARTIGO2['N'][i])} / {mil(r.nobs)} |" for i, r in enumerate(usar.values())) + f" {mil(regs[56].nobs)} |")
    L.append("| Pseudo-R² |" + "".join(f" {br(ARTIGO2['R2'][i])} / {br(r.prsquared)} |" for i, r in enumerate(usar.values())) + f" {br(regs[56].prsquared)} |")
    L += ["", "Dummies de UF em todas. Todos os coeficientes são significativos a 5%, salvo os marcados com (n.s.).",
          "A 51ª do artigo cobre 2000-2002; a nossa, só 2002. A 56ª cobre 2019-2020 e não existe no artigo;",
          "nela o governo só teve um partido com ministério (PSL, em 2019), e o primeiro coeficiente não se estima."]
    (RESULTADOS / "tab2_probit.md").write_text("\n".join(L) + "\n")
    print("\n".join(L), "\n")
    # efeito em pontos percentuais de ser para município
    for leg, r in usar.items():
        m = r.get_margeff(dummy=True, at="overall").summary_frame()
        print(leg, "efeito médio de município (p.p.):", br(100 * m.loc["municipio"].iloc[0], 1), "| ministério-coligação:", br(100 * m.loc["min_part_col"].iloc[0], 1))
    # razão de Mills: probabilidade média das emendas do deputado -> phi(z)/Phi(z)
    M = e[e.deputado_id.notna()].groupby(["ano", "deputado_id"]).p.mean().reset_index()
    z = norm.ppf(M.p.clip(1e-4, 1 - 1e-4))
    M["mills"] = norm.pdf(z) / norm.cdf(z)
    M.to_parquet(DADOS / "mills.parquet", index=False)

    P = pd.read_csv(INSUMOS / "painel_deputado_ano.csv", dtype={"deputado_id": str}).merge(M, on=["ano", "deputado_id"], how="left")
    A = P[P.ano.isin(ANOS_ARTIGO)]
    base = ["apoio_t1", "prop_liq", "esquerda", "coligacao", "prop_min_col", "prop_municipio"]
    S, E = preparar(A, "s"), preparar(A, "e")
    # ------------------------------------------------------------- Tabela 3
    res = {"(1) Todas as singulares": painel(S, "ln_liq", base + ["mills"]),
           "(2) Só linhas exatas": painel(E, "ln_liq", base + ["mills"]),
           "(3) = (2), com comissão, 2007-2017": painel(E, "ln_liq", base + ["comissao", "mills"]),
           "(4) = (2), sem Mills": painel(E, "ln_liq", base),
           "(5) = (2), sem proporção liquidada": painel(E, "ln_liq", [b for b in base if b != "prop_liq"] + ["mills"]),
           "(6) = (2), efeitos fixos": painel(E, "ln_liq", base + ["mills"], "ef")}
    ordem = ["apoio_t1", "prop_liq", "comissao", "esquerda", "coligacao", "prop_min_col", "prop_municipio", "mills", "const"]
    t3 = tabela(res, ordem, "Tabela 3: modelo principal (y = ln do valor liquidado). Coeficiente (p-valor)", ARTIGO3)
    # Hausman (forma clássica) entre EF e EA
    fe, re_ = res["(6) = (2), efeitos fixos"], res["(2) Só linhas exatas"]
    v = [k for k in base + ["mills"] if k in fe.params]
    cls = lambda mod: mod(re_.model.dependent.dataframe, re_.model.exog.dataframe)
    f0 = PanelOLS(re_.model.dependent.dataframe, re_.model.exog.dataframe, entity_effects=True, drop_absorbed=True).fit()
    r0 = cls(RandomEffects).fit()
    dif = (f0.params[v] - r0.params[v]).to_numpy()
    H = float(dif @ np.linalg.pinv((f0.cov.loc[v, v] - r0.cov.loc[v, v]).to_numpy()) @ dif)
    t3 += f"\nDummies de ano em todas; erros agrupados por deputado. Hausman (EF contra EA, coluna 2): {br(H, 1)}, p = {p_txt(chi2.sf(H, len(v)))}.\n"
    (RESULTADOS / "tab3_principal.md").write_text(t3)
    print("\n" + t3)
    # ------------------------------------------------------------- Tabela 4
    r4 = {"Todas as singulares": painel(S, "n_liq", base), "Só linhas exatas": painel(E, "n_liq", base)}
    t4 = tabela(r4, [o for o in ordem if o != "mills"], "Tabela 4: sem correção de seleção (y = número de emendas liquidadas)", ARTIGO4)
    (RESULTADOS / "tab4_sem_correcao.md").write_text(t4)
    print(t4)
    print("Deputado-ano com alguma singular:", int(S.n_s.notna().sum()), "| com liquidado > 0:", int((S.liq > 0).sum()), "| de", len(S))
    print("liq/emp, linhas exatas, por ano:", (E.groupby("ano").liq_e.sum() / E.groupby("ano").emp_e.sum()).round(3).to_dict())
    # quem sustenta o coeficiente do apoio: valor das emendas ou execução?
    for y in ("ln_valor", "prop_liq"):
        r = painel(E, y, [b for b in base if b != "prop_liq"] + ["mills"])
        print("y =", y, {k: (round(r.params[k], 3), round(r.pvalues[k], 3)) for k in ("apoio_t1", "esquerda", "coligacao")}, int(r.nobs))
    # antes de 2015, quando "liquidado" era igual ao empenhado, e depois
    for rot, c in (("2002-2014", E[E.ano <= 2014]), ("2015-2017", E[E.ano >= 2015])):
        r = painel(c, "ln_liq", base + ["mills"])
        print(rot, {k: (round(r.params[k], 3), round(r.pvalues[k], 3)) for k in base + ["mills"]}, int(r.nobs))
