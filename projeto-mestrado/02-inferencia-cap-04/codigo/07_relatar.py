"""Experimento 7 do cap. 4 (seção 4.6): como relatar os resultados.

O livro recomenda: coeficientes com o erro-padrão entre parênteses logo abaixo, n e R² em cada coluna, a
variável dependente e as unidades no título, e o tipo de erro-padrão numa nota. Aqui montamos as duas tabelas
centrais da pasta 01 nesse formato (com o erro-padrão agrupado por deputado, pelo experimento 6) e um quadro
com cada achado da pasta 01, o erro-padrão adequado a ele e o veredito.
Saídas: resultados/tabela_principal.md e resultados/quadro_achados.md.
"""
import pandas as pd

import comum
from comum import br, leia, titulo, valor_p


def cel(m, termo, casas):
    if termo not in m.params:
        return "", ""
    return br(m.params[termo], casas), f"({br(m.bse[termo], casas)})"


def tabela_md(titulo_tab, modelos, termos, casas, notas, extras):
    """Tabela em Markdown no formato do cap. 4: coeficiente e, na linha de baixo, o erro-padrão entre parênteses."""
    nomes = list(modelos)
    out = [f"**{titulo_tab}**", "", "| | " + " | ".join(f"({i + 1}) {n}" for i, n in enumerate(nomes)) + " |",
           "|---|" + "---:|" * len(nomes)]
    for t, rotulo in termos:
        cs = [cel(m, t, casas) for m in modelos.values()]
        out.append(f"| {rotulo} | " + " | ".join(c[0] for c in cs) + " |")
        out.append("| | " + " | ".join(c[1] for c in cs) + " |")
    for rotulo, f in extras:
        out.append(f"| {rotulo} | " + " | ".join(f(m) for m in modelos.values()) + " |")
    out += ["", *[f"_{n}_  " for n in notas], ""]
    return "\n".join(out)


def agrupado(formula, dados):
    return comum.mqo(formula, dados, cov="cluster", grupos=comum.codigos(dados["deputado_id"]))


def main():
    titulo("7.1 Tabela 1: frac_paga e apoio ao governo (Lição 2.3 da pasta 01)")
    d2 = comum.painel_exp2()
    t1 = {"2015-26": agrupado(comum.F_EXP2, d2)}
    for g, (a, b) in comum.GOVERNOS_EXP2.items():
        q = d2[d2["ano"].between(a, b) & d2["governo"].eq(g)]
        t1[g] = agrupado(comum.F_EXP2, q)
    termos = [("exec_pag", "frac_paga"), ("na_base", "na_base"), ("lider", "lider"), ("pres_comissao", "pres_comissao")]
    extras = [("dummies de ano", lambda m: "sim"), ("n", lambda m: str(int(m.nobs))), ("R²", lambda m: br(m.rsquared, 3)),
              ("deputados (grupos)", lambda m: str(len(set(m.model.data.frame["deputado_id"]))))]
    notas = ["Variável dependente: apoio_gov, fração das votações orientadas em que o deputado seguiu o governo (0 a 1). "
             "frac_paga = pago no ano ÷ autorizado da cota de emendas individuais (0 a 1).",
             "Erro-padrão entre parênteses, agrupado por deputado (o deputado aparece em vários anos; ver experimento 6).",
             "O painel é deputado × ano × governo: na coluna (1), 2016 entra com uma linha para Dilma e outra para "
             "Temer; as colunas (2) a (4) usam só os anos e as linhas de cada governo."]
    tab1 = tabela_md("Tabela 1. MQO de apoio_gov em frac_paga, deputado × ano", t1, termos, 3, notas, extras)
    print(tab1)
    leia("Como ler uma coluna: o coeficiente de cima, o erro-padrão embaixo. Uma conta de cabeça: se o "
         "coeficiente for mais que o dobro do erro-padrão, rejeita-se b = 0 a 5% (bilateral). Coluna (1): "
         f"{br(t1['2015-26'].params['exec_pag'], 3)} / {br(t1['2015-26'].bse['exec_pag'], 3)} ≈ "
         f"{br(t1['2015-26'].tvalues['exec_pag'], 1)}.")
    leia("Por que não asteriscos: o livro e muitas revistas preferem o erro-padrão, que permite ao leitor fazer "
         "qualquer teste e qualquer IC; asteriscos escondem o tamanho da incerteza.")

    titulo("7.2 Tabela 2: o apoio e a ordem da fila (Lição 5.4 da pasta 01)")
    t2 = {}
    for g in comum.PERIODOS_DIA:
        q = comum.painel_dia_metade(g)
        t2[g] = agrupado(comum.f_dia_metade(q), q)
    for g in ("Bolsonaro", "Lula 3"):
        q = comum.painel_dia_metade(g)
        t2[f"{g} + partido"] = agrupado(comum.f_dia_metade(q, " + C(partido)"), q)
    termos2 = [("apoio_gov", "apoio_gov"), ("na_base", "na_base"), ("lider", "lider"), ("pres_comissao", "pres_comissao"),
               ("frac_ff", "frac_ff"), ("frac_pix", "frac_pix")]
    extras2 = [("dummies de ano", lambda m: "sim"),
               ("dummies de partido", lambda m: "sim" if any(t.startswith("C(partido)") for t in m.params.index) else "não"),
               ("n", lambda m: str(int(m.nobs))), ("R²", lambda m: br(m.rsquared, 3))]
    notas2 = ["Variável dependente: dia_metade, dia do ano em que o deputado chegou à metade do que recebeu da cota "
              "no ano (1 a 365). Coeficiente negativo = recebe antes.",
              "frac_ff e frac_pix: fração do pago do deputado que foi fundo a fundo (saúde) e transferência especial "
              "(Pix). Não havia Pix no governo Temer.",
              "Erro-padrão entre parênteses, agrupado por deputado. Exclui o 1º ano de cada legislatura."]
    tab2 = tabela_md("Tabela 2. MQO de dia_metade em apoio_gov, deputado × ano", t2, termos2, 1, notas2, extras2)
    print(tab2)
    (comum.RESULTADOS / "tabela_principal.md").write_text(
        "# Tabelas no formato do cap. 4 (seção 4.6)\n\nGeradas por `codigo/07_relatar.py`.\n\n" + tab1 + "\n" + tab2,
        encoding="utf-8")
    print("Gravada em resultados/tabela_principal.md")

    titulo("7.3 O que sobrevive: cada achado da pasta 01 com o erro-padrão adequado")
    achados = []

    def add(h, achado, b, ep, p, tipo, veredito):
        achados.append((h, achado, b, ep, p, tipo, veredito))

    m = agrupado(comum.F_EXP1, comum.painel_exp1())
    add("A", "Apoio, com a base constante, maior depois de 2015 (pos_ec86)", br(m.params["pos_ec86"], 4),
        br(m.bse["pos_ec86"], 4), valor_p(m.pvalues["pos_ec86"]), "agrupado (deputado)",
        "frágil: some com o corte em 2014 (LDO 2014, exp. 9); não é causal")
    m = t1["2015-26"]
    add("A/B", "Quem recebe mais da cota no ano vota mais com o governo (frac_paga)", br(m.params["exec_pag"], 3),
        br(m.bse["exec_pag"], 3), valor_p(m.pvalues["exec_pag"]), "agrupado (deputado)", "sobrevive (associação)")

    g = d2[(d2["ano"].between(2016, 2018) & d2["governo"].eq("Temer")) |
           (d2["ano"].between(2019, 2022) & d2["governo"].eq("Bolsonaro")) |
           (d2["ano"].between(2023, 2026) & d2["governo"].eq("Lula 3"))].copy()
    g["bolso"] = g["governo"].eq("Bolsonaro").astype(int)
    g["lula"] = g["governo"].eq("Lula 3").astype(int)
    regs = ["exec_pag", "na_base", "lider", "pres_comissao"]
    mg = agrupado("apoio_gov ~ " + " + ".join(regs + [f"{x}:{h}" for x in regs for h in ("bolso", "lula")]) + " + C(ano)", g)
    fi = mg.f_test("exec_pag:bolso = 0, exec_pag:lula = 0")
    add("A", "O elo frac_paga → apoio é o mesmo nos 3 governos? (F, q = 2)", "", "", valor_p(float(fi.pvalue)),
        "agrupado (deputado)", "rejeita: o Temer é mais fraco")
    td = mg.t_test("exec_pag:lula - exec_pag:bolso = 0")
    add("A", "Lula 3 - Bolsonaro no elo frac_paga → apoio", br(float(td.effect[0]), 3), br(float(td.sd[0, 0]), 3),
        valor_p(float(td.pvalue)), "agrupado (deputado)", "não se distinguem")

    regs = ["apoio_gov", "na_base", "lider", "pres_comissao", "frac_ff", "frac_pix"]
    qq = []
    for nome in ("Bolsonaro", "Lula 3"):
        q = comum.painel_dia_metade(nome).copy()
        q["lula"] = int(nome == "Lula 3")
        qq.append(q)
    qq = pd.concat(qq, ignore_index=True)
    md = agrupado("dia_metade ~ " + " + ".join(regs + [f"{r}:lula" for r in regs]) + " + C(ano)", qq)
    m = t2["Lula 3"]
    add("B", "Lula 3: quem vota com o governo recebe antes (dias, apoio 0 → 1)", br(m.params["apoio_gov"], 1),
        br(m.bse["apoio_gov"], 1), valor_p(m.pvalues["apoio_gov"]), "agrupado (deputado)", "sobrevive, inclusive dentro do partido")
    add("B", "Lula 3 - Bolsonaro nesse elo (dias)", br(md.params["apoio_gov:lula"], 1), br(md.bse["apoio_gov:lula"], 1),
        valor_p(md.pvalues["apoio_gov:lula"]), "agrupado (deputado)", "sobrevive: mais forte no Lula 3")
    m = t2["Bolsonaro + partido"]
    add("B", "Bolsonaro: o mesmo elo, dentro do partido", br(m.params["apoio_gov"], 1), br(m.bse["apoio_gov"], 1),
        valor_p(m.pvalues["apoio_gov"]), "agrupado (deputado)", "some: a fila era por partido")

    d = comum.carregar_painel()
    d8 = d[d["ano"].between(2023, 2026) & (d["n_votos"] >= comum.MIN_VOTOS_ANO)].copy()
    d8["apoiou_rp8"] = (d8["apoios_rp8"] > 0).astype(int)
    m8 = agrupado("apoiou_rp8 ~ na_base + lider + pres_comissao + apoio_gov + C(ano)", d8)
    add("D", "Líder apoia mais emenda de comissão (probabilidade)", br(m8.params["lider"], 3), br(m8.bse["lider"], 3),
        valor_p(m8.pvalues["lider"]), "agrupado (deputado)", "sobrevive")
    tt = m8.t_test("lider - pres_comissao = 0")
    add("D", "Líder - presidente de comissão nessa probabilidade", br(float(tt.effect[0]), 3), br(float(tt.sd[0, 0]), 3),
        valor_p(float(tt.pvalue)), "agrupado (deputado)", "não se distinguem")
    s = d[d["rp8_saude_mi"].notna() & (d["n_votos"] >= comum.MIN_VOTOS_ANO)].drop_duplicates(["deputado_id", "ano"])
    ms = comum.mqo(f"rp8_saude_mi ~ {comum.CONTROLES} + apoio_gov", s[s["ano"].eq(2025)], cov="HC1")
    add("C/D", "Líder pediu mais RP-8 da saúde em 2025 (R$ mi)", br(ms.params["lider"], 1), br(ms.bse["lider"], 1),
        valor_p(ms.pvalues["lider"]), "HC1",
        "sobrevive, mas impreciso (IC95 de R$ {} a {} mi)".format(*(br(x, 0) for x in ms.conf_int().loc["lider"])))

    v, p2, e6 = comum.deputado_votacao()
    xs = ["pago_antes", "pago_depois", "na_base"]
    res = comum.tirar_medias(v, ["seguiu_gov"] + xs, ["idVotacao", "deputado_id"])
    mv = comum.mqo_residuos(res, "seguiu_gov", xs, cov="cluster", grupos=comum.codigos(v["deputado_id"], v["idVotacao"]))
    add("A/B", "Deputado × votação: R$ 1 mi pago nos 30 dias antes → seguiu o governo", br(mv.params["pago_antes"], 5),
        br(mv.bse["pago_antes"], 5), valor_p(mv.pvalues["pago_antes"]), "agrupado (deputado e votação)", "nada")
    add("A/B", "Placebo: R$ 1 mi pago nos 30 dias depois", br(mv.params["pago_depois"], 5), br(mv.bse["pago_depois"], 5),
        valor_p(mv.pvalues["pago_depois"]), "agrupado (deputado e votação)", "nada (como deve ser)")

    cal = e6.serie_diaria(p2, v).loc["2023-01-01":]
    mh = comum.mqo("total ~ antes_chave + depois_chave + antes_vot + depois_vot + dia_util + C(ano_mes)", cal,
                   cov="HAC", maxlags=14)
    add("A/B", "Lula 3: R$ mi pagos por dia a mais na semana antes de votação-chave", br(mh.params["antes_chave"], 1),
        br(mh.bse["antes_chave"], 1), valor_p(mh.pvalues["antes_chave"]), "Newey-West (14 dias)", "não sobrevive sozinho")
    tdd = mh.t_test("antes_chave - depois_chave = 0")
    add("A/B", "Lula 3: semana antes - semana depois (R$ mi por dia)", br(float(tdd.effect[0]), 1), br(float(tdd.sd[0, 0]), 1),
        valor_p(float(tdd.pvalue)), "Newey-West (14 dias)", "fraco (indício)")

    a4 = comum.anual_exp4().dropna(subset=["frac_discr"])
    m4 = comum.mqo("apoio_gov ~ frac_discr", a4, cov="HAC", maxlags=1)
    add("C", f"Apoio médio anual × fatia discricionária (n = {int(m4.nobs)} anos)", br(m4.params["frac_discr"], 3),
        br(m4.bse["frac_discr"], 3), valor_p(m4.pvalues["frac_discr"]), "Newey-West (1 ano)", "sem informação")

    cab = ["Hipótese", "Achado (pasta 01)", "Estimativa", "Erro-padrão", "Valor-p", "Erro-padrão usado", "Veredito"]
    md_q = ["# O que sobrevive à inferência", "", "Gerado por `codigo/07_relatar.py`. Hipóteses: A (governo mais fraco), "
            "B (com quem negocia), C (outras moedas), D (líderes). 'Sobrevive' = rejeita b = 0 a 5% com o erro-padrão "
            "adequado; não quer dizer causal.", "",
            "| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    for a in achados:
        md_q.append("| " + " | ".join(a) + " |")
        print(f"[{a[0]:>3s}] {a[1][:70]:70s} {a[2]:>9s} ({a[3]:>8s})  p {a[4]:>7s}  {a[6]}")
    (comum.RESULTADOS / "quadro_achados.md").write_text("\n".join(md_q) + "\n", encoding="utf-8")
    print("Gravado em resultados/quadro_achados.md")
    leia("O quadro é o resumo honesto da pasta 01 depois do cap. 4: as associações anuais (frac_paga ↔ apoio, apoio ↔ "
         "ordem da fila) resistem; o 'pagamento na véspera do voto' não resiste no nível do deputado e é só um "
         "indício na série diária; o que o líder faz com as emendas de comissão resiste, com muita imprecisão.")
    leia("'Sobrevive' quer dizer que o acaso amostral dificilmente produziria o número. Não quer dizer que a relação "
         "é causal: isso depende do desenho (RLM.4), e é o assunto do DESENHO.md.")


if __name__ == "__main__":
    main()
