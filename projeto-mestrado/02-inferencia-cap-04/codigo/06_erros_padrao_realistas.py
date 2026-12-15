"""Experimento 6: o erro-padrão do cap. 4 serve para os nossos dados? (prévia dos caps. 8, 12 e 13-14)

Tudo o que o cap. 4 calcula (t, valor-p, IC, F) parte de um erro-padrão que supõe RLM.5 (a variância do erro
é a mesma para todas as observações) e amostragem aleatória (RLM.2: as observações não têm nada em comum).
Nos nossos dados isso não vale:
- o mesmo deputado aparece em vários anos e em centenas de votações (os erros dele andam juntos);
- a mesma votação junta 500 deputados (um choque da votação atinge todos);
- na série diária, um dia parece com o dia anterior (autocorrelação).
O MQO continua não viesado (isso depende de RLM.1-4); o que fica errado é o ERRO-PADRÃO. As correções:
- HC1 (cap. 8): robusto à variância diferente entre observações;
- agrupado por deputado ou por votação, ou nos dois sentidos (caps. 13-14);
- Newey-West, ou HAC (cap. 12): robusto à autocorrelação de uma série de tempo.
"""
import matplotlib.pyplot as plt

import comum
from comum import br, leia, titulo, valor_p


def tres_erros(formula, dados, termo):
    """O mesmo MQO com os três erros-padrão: o do cap. 4, o HC1 e o agrupado por deputado."""
    us = comum.mqo(formula, dados)
    hc = comum.mqo(formula, dados, cov="HC1")
    cl = comum.mqo(formula, dados, cov="cluster", grupos=comum.codigos(dados["deputado_id"]))
    return us, hc, cl


def main():
    painel = []   # (rótulo, ep do cap. 4, ep realista) para a figura

    titulo("6.1 Diagnóstico: os resíduos de um mesmo deputado andam juntos?")
    d2 = comum.painel_exp2()
    m = comum.mqo(comum.F_EXP2, d2)
    r = d2.assign(u=m.resid).sort_values(["deputado_id", "ano"]).drop_duplicates(["deputado_id", "ano"], keep="last")
    r["u_ant"] = r.groupby("deputado_id")["u"].shift()
    rho = r[["u", "u_ant"]].dropna().corr().iloc[0, 1]
    print(f"Lição 2.3 (apoio_gov ~ frac_paga + cargos + base + ano): correlação entre o resíduo de um deputado num ano "
          f"e o dele no ano anterior = {br(rho, 2)}")
    dp = d2.assign(u=m.resid).groupby("na_base")["u"].std()
    print(f"desvio-padrão do resíduo: fora da base = {br(dp.loc[0], 3)}; na base = {br(dp.loc[1], 3)}")
    leia(f"Se as observações fossem independentes, essa correlação seria perto de zero. Ela é {br(rho, 2)}: quem "
         "vota mais com o governo do que o modelo prevê num ano tende a fazer o mesmo no ano seguinte. O erro-padrão "
         "do cap. 4 conta cada deputado-ano como uma informação nova; na verdade, parte dela é repetida.")
    leia("E a variância do resíduo muda com o grupo (heteroscedasticidade, cap. 8): RLM.5 também falha.")

    titulo("6.2 Painel deputado × ano: erro-padrão do cap. 4, robusto (HC1) e agrupado por deputado")
    casos = [("Exp. 1: pos_ec86", comum.F_EXP1, comum.painel_exp1(), "pos_ec86", 4),
             ("Lição 2.3: frac_paga", comum.F_EXP2, d2, "exec_pag", 4)]
    for g, (a, b) in comum.GOVERNOS_EXP2.items():
        casos.append((f"frac_paga, {g}", comum.F_EXP2, d2[d2["ano"].between(a, b) & d2["governo"].eq(g)], "exec_pag", 4))
    for g in comum.PERIODOS_DIA:
        q = comum.painel_dia_metade(g)
        casos.append((f"dia_metade, {g}", comum.f_dia_metade(q), q, "apoio_gov", 2))
    print(f"{'':24s} {'b':>9s} {'ep cap.4':>9s} {'ep HC1':>9s} {'ep agrup.':>9s} {'t cap.4':>8s} {'t agrup.':>8s} {'p agrup.':>9s} {'deputados':>9s}")
    for nome, f, dados, termo, casas in casos:
        us, hc, cl = tres_erros(f, dados, termo)
        print(f"{nome:24s} {br(us.params[termo], casas):>9s} {br(us.bse[termo], casas):>9s} {br(hc.bse[termo], casas):>9s} "
              f"{br(cl.bse[termo], casas):>9s} {br(us.tvalues[termo], 2):>8s} {br(cl.tvalues[termo], 2):>8s} "
              f"{valor_p(cl.pvalues[termo]):>9s} {dados['deputado_id'].nunique():>9d}")
        painel.append((nome, us.bse[termo], cl.bse[termo]))
    leia("O coeficiente é o mesmo nas três colunas: só muda o erro-padrão. O HC1 muda pouco aqui; o agrupado por "
         "deputado aumenta o erro-padrão em até 50%, porque reconhece que os anos de um mesmo deputado não são "
         "independentes.")
    leia("O que sobrevive: frac_paga → apoio continua com t acima de 2 em todos os governos menos o Temer; "
         "apoio → dia_metade continua forte no Lula 3 e no Temer. Bolsonaro fica no limite. pos_ec86 perde força.")

    titulo("6.3 O teste F com erro-padrão agrupado: as dummies de partido na ordem da fila (5.2)")
    for g in ("Bolsonaro", "Lula 3"):
        q = comum.painel_dia_metade(g)
        f = comum.f_dia_metade(q, " + C(partido)")
        us = comum.mqo(f, q)
        cl = comum.mqo(f, q, cov="cluster", grupos=comum.codigos(q["deputado_id"]))
        partidos = [t for t in us.params.index if t.startswith("C(partido)")]
        h0 = " = 0, ".join(partidos) + " = 0"
        fu, fc = us.f_test(h0), cl.f_test(h0)
        print(f"{g:10s} F partidos: cap. 4 = {br(float(fu.fvalue), 2)} (p {valor_p(float(fu.pvalue))});  agrupado = "
              f"{br(float(fc.fvalue), 2)} (p {valor_p(float(fc.pvalue))}).  apoio_gov dentro do partido: "
              f"{br(cl.params['apoio_gov'], 1)} (t agrupado {br(cl.tvalues['apoio_gov'], 2)})")
    leia("O F também depende do erro-padrão: a versão agrupada (o F de Wald do statsmodels) usa a matriz de "
         "variância agrupada. A conclusão do 5.2 se mantém: no Bolsonaro o partido organiza a fila e o apoio "
         "individual some; no Lula 3 o apoio individual continua pesando dentro do partido.")
    leia("Cuidado com o tamanho do F agrupado do Lula 3: com quase 20 restrições e partidos de 1 ou 2 deputados, a "
         "matriz agrupada estima cada dummy de partido pequeno com 1 ou 2 grupos e o F fica instável. Leia só a "
         "direção (o partido importa), não o número.")

    titulo("6.4 Um caso em que a variância muda muito: os pedidos de emenda de comissão da saúde (Lição 3.4)")
    s = comum.carregar_painel()
    s = s[s["rp8_saude_mi"].notna() & (s["n_votos"] >= comum.MIN_VOTOS_ANO)].drop_duplicates(["deputado_id", "ano"])
    for ano in (2025, 2026):
        f = f"rp8_saude_mi ~ {comum.CONTROLES} + apoio_gov"
        a = s[s["ano"].eq(ano)]
        us, hc = comum.mqo(f, a), comum.mqo(f, a, cov="HC1")
        print(f"{ano}: lider b = {br(us.params['lider'], 2)};  ep cap. 4 = {br(us.bse['lider'], 2)} (t {br(us.tvalues['lider'], 1)});"
              f"  ep HC1 = {br(hc.bse['lider'], 2)} (t {br(hc.tvalues['lider'], 1)}, p {valor_p(hc.pvalues['lider'])})")
        painel.append((f"RP-8 saúde, líder {ano}", us.bse["lider"], hc.bse["lider"]))
    leia("Aqui o HC1 multiplica o erro-padrão por 4. Motivo: quase todos pedem pouco, e uns poucos (os líderes) "
         "pedem muito, com valores muito diferentes entre si. A variância do erro é enorme justamente no grupo "
         "que interessa. O líder continua pedindo mais (t perto de 3), mas o intervalo de confiança fica 4 vezes "
         "mais largo: o 'R$ 34 milhões a mais' é uma estimativa bem menos precisa do que parecia.")

    titulo("6.5 Deputado × votação: agrupar por deputado, por votação ou pelos dois")
    v, p2, e6 = comum.deputado_votacao()
    xs = ["pago_antes", "pago_depois", "na_base"]
    res = comum.tirar_medias(v, ["seguiu_gov"] + xs, ["idVotacao", "deputado_id"])
    grupos = {"cap. 4": None, "por deputado": comum.codigos(v["deputado_id"]),
              "por votação": comum.codigos(v["idVotacao"]), "dois sentidos": comum.codigos(v["deputado_id"], v["idVotacao"])}
    print(f"{len(v)} linhas, {v['deputado_id'].nunique()} deputados, {v['idVotacao'].nunique()} votações; seguiu_gov = "
          "b_a·pago_antes + b_d·pago_depois + na_base + dummies de votação e de deputado")
    print(f"{'erro-padrão':14s} {'b antes':>9s} {'ep':>9s} {'t':>6s} {'b depois':>9s} {'ep':>9s} {'t':>6s} {'p (depois)':>11s}")
    mods = {}
    for nome, gr in grupos.items():
        mm = comum.mqo_residuos(res, "seguiu_gov", xs, cov="cluster" if gr is not None else "nonrobust", grupos=gr)
        mods[nome] = mm
        print(f"{nome:14s} {br(mm.params['pago_antes'], 5):>9s} {br(mm.bse['pago_antes'], 5):>9s} {br(mm.tvalues['pago_antes'], 2):>6s} "
              f"{br(mm.params['pago_depois'], 5):>9s} {br(mm.bse['pago_depois'], 5):>9s} {br(mm.tvalues['pago_depois'], 2):>6s} "
              f"{valor_p(mm.pvalues['pago_depois']):>11s}")
    painel.append(("Deputado × votação: pago depois", mods["cap. 4"].bse["pago_depois"], mods["dois sentidos"].bse["pago_depois"]))
    leia("O placebo (pago DEPOIS do voto) não pode ter causado o voto. Com o erro-padrão do cap. 4, ele 'dá' t de "
         f"{br(mods['cap. 4'].tvalues['pago_depois'], 1)}; agrupando nos dois sentidos, t de "
         f"{br(mods['dois sentidos'].tvalues['pago_depois'], 1)}. O placebo significativo era um sintoma do "
         "erro-padrão errado, não de um efeito.")
    leia("Com 1,1 milhão de linhas, a amostra 'efetiva' é muito menor: são algumas centenas de deputados e alguns "
         "milhares de votações, e é a variação ENTRE eles que informa. Regra prática para a dissertação: em "
         "deputado × votação, agrupar nos dois sentidos (Cameron, Gelbach e Miller, 2011).")

    titulo("6.6 Série diária (Lula 3): HC1 e Newey-West")
    cal = e6.serie_diaria(p2, v).loc["2023-01-01":]
    f = "total ~ antes_chave + depois_chave + antes_vot + depois_vot + dia_util + C(ano_mes)"
    us = comum.mqo(f, cal)
    u = us.resid
    n1 = max(1, round(len(cal) / 100))
    topo = cal["total"].nlargest(n1).sum() / cal["total"].sum()
    var = (u ** 2).groupby(cal["antes_chave"]).mean()
    print(f"{len(cal)} dias. Autocorrelação do resíduo: 1 dia = {br(u.autocorr(1), 2)}; 7 dias = {br(u.autocorr(7), 2)}. "
          f"Os {n1} maiores dias (1%) concentram {br(100 * topo, 0)}% do pago.")
    print(f"Variância do resíduo: nas semanas antes de votação-chave = {br(var.loc[1], 0)}; nos outros dias = "
          f"{br(var.loc[0], 0)} ({br(var.loc[1] / var.loc[0], 1)} vezes)")
    print(f"{'erro-padrão':14s} {'b antes':>8s} {'ep':>7s} {'valor-p':>8s} {'b depois':>9s} {'ep':>7s} {'F antes=depois=0':>17s} {'antes - depois':>15s}")
    for nome, cov, lags in (("cap. 4", "nonrobust", None), ("HC1", "HC1", None), ("HAC, 7 dias", "HAC", 7), ("HAC, 14 dias", "HAC", 14),
                            ("HAC, 30 dias", "HAC", 30)):
        mm = comum.mqo(f, cal, cov=cov, maxlags=lags)
        fj = mm.f_test("antes_chave = 0, depois_chave = 0")
        td = mm.t_test("antes_chave - depois_chave = 0")
        print(f"{nome:14s} {br(mm.params['antes_chave'], 1):>8s} {br(mm.bse['antes_chave'], 1):>7s} "
              f"{valor_p(mm.pvalues['antes_chave']):>8s} {br(mm.params['depois_chave'], 1):>9s} {br(mm.bse['depois_chave'], 1):>7s} "
              f"{'p ' + valor_p(float(fj.pvalue)):>17s} {'p ' + valor_p(float(td.pvalue)):>15s}")
        if lags == 14:
            painel.append(("Série diária Lula 3: antes_chave", us.bse["antes_chave"], mm.bse["antes_chave"]))
    leia("y = R$ milhões pagos no dia (Lição 6.1 da pasta 01). Aqui o resíduo de hoje quase não se parece com o de "
         "ontem; o problema é outro: poucos dias gigantes. O pagamento vem em lotes, e alguns lotes caíram nas "
         "semanas antes de votações-chave. A variância do erro é muito maior justamente nesses dias (RLM.5 falha).")
    leia("O HC1 (cap. 8) já quase dobra o erro-padrão; o Newey-West (cap. 12), que corrige a variância diferente E "
         "a autocorrelação, acrescenta pouco. Numa série de tempo, use o Newey-West: ele cobre os dois problemas.")
    leia("Com ele, o 'a mais na semana antes da votação-chave' deixa de ser significativo sozinho (valor-p acima "
         "de 0,10). O que resiste, no limite, é a DIFERENÇA antes - depois (valor-p perto de 0,03): o pagamento é "
         "maior antes que depois. É um indício fraco, a ser testado com um desenho melhor (DESENHO.md).")

    titulo("6.7 Resumo: quanto o erro-padrão cresce")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    rot = [p[0] for p in painel]
    raz = [p[2] / p[1] for p in painel]
    ax.barh(range(len(raz)), raz, color="#4c72b0")
    ax.axvline(1, color="black", lw=0.8)
    ax.set_yticks(range(len(raz)))
    ax.set_yticklabels(rot, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("erro-padrão realista ÷ erro-padrão do cap. 4")
    ax.set_xlim(0, max(raz) * 1.12)
    ax.set_title("Quanto o erro-padrão cresce com a correção adequada (agrupado, HC1 ou Newey-West)", fontsize=10)
    for i, x in enumerate(raz):
        ax.text(x + 0.03, i, br(x, 1) + "×", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig4_erros_padrao.png", dpi=150)
    for nome, a, b in painel:
        print(f"{nome:36s} ep cap. 4 = {br(a, 5):>9s}  realista = {br(b, 5):>9s}  ({br(b / a, 1)}×)")
    print("Figura gravada em resultados/fig4_erros_padrao.png")
    leia("Painel deputado × ano: agrupado por deputado. Pedidos de RP-8: HC1. Deputado × votação: agrupado nos dois "
         "sentidos. Série diária: Newey-West com 14 dias. Em todos, o erro-padrão realista é maior, às vezes "
         "muito maior. Por isso a tabela final (experimento 7) relata o realista.")


if __name__ == "__main__":
    main()
