"""Experimento 2 (hipóteses A, B e C): deputados com mais emendas pagas votam mais com o governo?

Ferramentas: regressão simples (cap. 2), a variância de x na fórmula da inclinação, regressão
múltipla, viés de variável omitida, parcialização (Frisch-Waugh-Lovell) e uma variável binária
como x (cap. 3).
Unidade: deputado × ano, 2015 a 2026. Emendas pelo SIGA Brasil, via gold do emendas-parlamentares.
"""
import matplotlib.pyplot as plt
import numpy as np

import comum
from comum import br, leia, pct, pp, titulo

CONTROLES = "na_base + lider + pres_comissao"
GOVERNOS = {"Temer": (2016, 2018), "Bolsonaro": (2019, 2022), "Lula 3": (2023, 2026)}


def main():
    d = comum.carregar_painel()
    d = d[(d["ano"] >= comum.ANO_EC86) & (d["n_votos"] >= comum.MIN_VOTOS_ANO) & (d["autorizado_mi"] > 0)].copy()
    d["exec_pag"] = d["pago_mi"] / d["autorizado_mi"]
    print(f"Amostra: {len(d)} deputado × ano com emenda autorizada, {d['deputado_id'].nunique()} deputados")

    titulo("2.1 A cota é fixa? Autorizado e execução por deputado, por ano")
    t = d.groupby("ano").agg(autorizado_medio=("autorizado_mi", "mean"), autorizado_dp=("autorizado_mi", "std"),
                             frac_empenhada=("exec_emp", "mean"), frac_empenhada_dp=("exec_emp", "std"),
                             frac_paga=("exec_pag", "mean"), frac_paga_dp=("exec_pag", "std"))
    print(t.round(3).to_string())
    leia(f"Desde 2019 o autorizado é o mesmo para todos os deputados (desvio-padrão perto de zero; "
         f"R$ {br(t.loc[2024, 'autorizado_medio'], 1)} milhões em 2024). O governo não escolhe QUANTO cada um tem.")
    leia(f"A fração empenhada sobe de {pct(t.loc[2015, 'frac_empenhada'])} (2015) para mais de 95% a partir de 2018, "
         f"com desvio-padrão de 3 a 7 pontos: quase todo mundo tem a cota inteira empenhada.")
    leia("O que ainda varia é a fração PAGA dentro do ano (desvio-padrão de 6 a 20 pontos). É ela o x deste experimento.")

    titulo("2.2 Regressão simples: apoio_gov = b0 + b1·frac_paga + u")
    s = comum.mqo("apoio_gov ~ exec_pag", d)
    print(comum.tabela_coef({"simples": s}, ["Intercept", "exec_pag"]))
    b1 = s.params["exec_pag"]
    leia(f"b1 = {br(b1)}: um deputado com 10 pontos percentuais a mais da cota paga no ano vota com o governo "
         f"{pp(b1 * 0.10)} a mais. Entre o que recebeu 70% e o que recebeu 100% da cota, {pp(b1 * 0.30)}.")
    leia(f"R² = {br(s.rsquared)}.")
    leia("A inclinação de MQO é cov(x, y) ÷ var(x) (cap. 2). Com a fração EMPENHADA, cuja variância quase "
         "desaparece depois de 2018, não haveria o que comparar: um x que não varia não explica nada.")

    titulo("2.3 Regressão múltipla: base, cargos e uma dummy por ano")
    m1 = comum.mqo(f"apoio_gov ~ exec_pag + {CONTROLES}", d)
    m2 = comum.mqo(f"apoio_gov ~ exec_pag + {CONTROLES} + C(ano)", d)
    termos = ["exec_pag", "na_base", "lider", "pres_comissao"]
    print(comum.tabela_coef({"simples": s, "+ base e cargos": m1, "+ ano": m2}, termos))
    c = d[["exec_pag", "na_base"]].corr().iloc[0, 1]
    leia(f"Com base e cargos constantes, b1 vai de {br(b1)} para {br(m1.params['exec_pag'])}. Correlação entre "
         f"frac_paga e na_base: {br(c)}.")
    leia("Viés de variável omitida: na_base aumenta o apoio e anda " + ("contra" if c < 0 else "junto com") +
         " a fração paga, então a regressão simples tinha viés " + ("para baixo" if c < 0 else "para cima") +
         " (Tabela 3.2 do livro).")
    leia(f"Dentro do mesmo ano (dummies de ano, prévia do cap. 7), b1 = {br(m2.params['exec_pag'])}: 10 pontos a "
         f"mais da cota paga andam junto com {pp(m2.params['exec_pag'] * 0.10)} de apoio. Estar na base vale "
         f"{pp(m2.params['na_base'])}.")

    titulo("2.4 Parcialização (Frisch-Waugh-Lovell)")
    r = comum.mqo(f"exec_pag ~ {CONTROLES} + C(ano)", d)
    d["exec_resid"] = r.resid
    fwl = comum.mqo("apoio_gov ~ exec_resid", d)
    print(f"b1 da múltipla com ano (2.3):                 {br(m2.params['exec_pag'], 6)}")
    print(f"b1 de apoio_gov ~ resíduo de frac_paga:        {br(fwl.params['exec_resid'], 6)}")
    leia("Iguais. A múltipla só usa a parte da fração paga que base, cargos e ano não explicam.")

    titulo("2.5 A relação mudou entre governos? A mesma regressão em cada um")
    # filtra também pelo governo: em 2016 cada deputado tem uma linha com Dilma e outra com Temer
    mods = {g: comum.mqo(f"apoio_gov ~ exec_pag + {CONTROLES} + C(ano)", d[d["ano"].between(a, b) & d["governo"].eq(g)])
            for g, (a, b) in GOVERNOS.items()}
    print(comum.tabela_coef(mods, termos))
    for g, m in mods.items():
        leia(f"{g}: 10 pontos a mais da cota paga, {pp(m.params['exec_pag'] * 0.10)} de apoio; "
             f"na base, {pp(m.params['na_base'])}.")
    leia("Sem erros-padrão (cap. 4) não sabemos se as diferenças entre colunas são maiores que o ruído.")

    titulo("2.6 A moeda discricionária: apoiar emenda de relator (2020-22) ou de comissão (2023-26)")
    d9 = d[d["ano"].between(*comum.ANOS_RP9)].copy()
    d9["apoiou_rp9"] = (d9["apoios_rp9"] > 0).astype(int)
    d8 = d[d["ano"].between(2023, 2026)].copy()
    d8["apoiou_rp8"] = (d8["apoios_rp8"] > 0).astype(int)
    m9 = comum.mqo(f"apoio_gov ~ apoiou_rp9 + exec_pag + {CONTROLES} + C(ano)", d9)
    m8 = comum.mqo(f"apoio_gov ~ apoiou_rp8 + exec_pag + {CONTROLES} + C(ano)", d8)
    print(comum.tabela_coef({"RP-9 2020-22": m9, "RP-8 2023-26": m8},
                            ["apoiou_rp9", "apoiou_rp8", "exec_pag", "na_base", "lider"]))
    leia(f"{pct(d9['apoiou_rp9'].mean())} dos deputados aparecem como apoiadores de alguma emenda de relator em "
         f"2020-22; {pct(d8['apoiou_rp8'].mean())}, de alguma emenda de comissão em 2023-26.")
    leia(f"Com x binário, o coeficiente é a diferença média de apoio entre quem apoiou e quem não apoiou, com o "
         f"resto constante: {pp(m9.params['apoiou_rp9'])} no RP-9 (Bolsonaro) e {pp(m8.params['apoiou_rp8'])} "
         "no RP-8 (Lula 3).")
    leia("A lista de apoiadores do RP-9 só foi publicada depois da ordem do STF e é incompleta: quem não aparece "
         "pode ter recebido sem registro. Isso é erro de medida no x (cap. 9).")

    titulo("2.7 Quem não apoia emenda de comissão? Comparando dentro do mesmo partido")
    p = d8.groupby("partido").agg(n=("apoiou_rp8", "size"), apoiou=("apoiou_rp8", "mean"), apoio=("apoio_gov", "mean"))
    print(p[p["n"] >= 40].sort_values("apoiou").round(2).to_string())
    m8p = comum.mqo(f"apoio_gov ~ apoiou_rp8 + exec_pag + {CONTROLES} + C(ano) + C(partido)", d8)
    outros = p[(p["n"] >= 40) & ~p.index.isin(["PL", "PSOL"])]["apoiou"]
    leia(f"No PL, principal partido de oposição, só {pct(p.loc['PL', 'apoiou'])} dos deputados apoiaram emenda de "
         f"comissão (no PSOL, {pct(p.loc['PSOL', 'apoiou'])}); nos outros partidos grandes, de {pct(outros.min(), 0)} "
         f"a {pct(outros.max(), 0)}. Quem não apoia é sobretudo a oposição, que vota "
         "contra o governo por outros motivos. na_base não capta isso inteiro (o PL nunca teve ministério, mas o "
         "União e o PP tiveram e votam bem menos com o governo).")
    leia(f"Com uma dummy por partido, o coeficiente de apoiou_rp8 cai de {pp(m8.params['apoiou_rp8'])} para "
         f"{pp(m8p.params['apoiou_rp8'])}: boa parte da diferença era o partido.")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(d["exec_resid"], d["apoio_gov"], s=4, alpha=0.25)
    xs = np.linspace(d["exec_resid"].min(), d["exec_resid"].max(), 50)
    ax.plot(xs, fwl.params["Intercept"] + fwl.params["exec_resid"] * xs, color="tab:red")
    ax.set_xlabel("fração da cota paga, depois de tirar base, cargos e ano (resíduo)")
    ax.set_ylabel("apoio ao governo")
    ax.set_title("Parcialização: a inclinação é o b1 da regressão múltipla")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig2_parcializacao.png", dpi=150)
    print("Figura gravada em resultados/fig2_parcializacao.png")


if __name__ == "__main__":
    main()
