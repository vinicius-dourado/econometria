"""Experimento 4 do cap. 4 (seção 4.4): testar uma combinação linear de parâmetros.

Muitas perguntas da pesquisa são sobre DIFERENÇAS de coeficientes: o líder pesa mais que o presidente de
comissão? O elo entre fidelidade e pagamento ficou mais forte no Lula 3 que no Bolsonaro? O pagamento ANTES
da votação pesa mais que o pagamento DEPOIS? Para H0: b1 - b2 = 0, o t é (b^1 - b^2) / ep(b^1 - b^2), e

    ep(b^1 - b^2) = raiz( Var(b^1) + Var(b^2) - 2·Cov(b^1, b^2) ).

O livro ensina um truque para o computador calcular esse erro-padrão: reescrever o modelo (reparametrizar)
para que theta = b1 - b2 apareça como coeficiente de uma variável.
"""
import numpy as np
import pandas as pd

import comum
from comum import br, leia, pp, titulo, valor_p


def main():
    titulo("4.1 O líder pesa mais que o presidente de comissão nas emendas de comissão? (Lição 3.3 da pasta 01)")
    d = comum.carregar_painel()
    d8 = d[d["ano"].between(2023, 2026) & (d["n_votos"] >= comum.MIN_VOTOS_ANO)].copy()
    d8["apoiou_rp8"] = (d8["apoios_rp8"] > 0).astype(int)
    x = "na_base + lider + pres_comissao + apoio_gov + C(ano)"
    m = comum.mqo(f"apoiou_rp8 ~ {x}", d8)
    print(comum.linha(m, "lider"))
    print(comum.linha(m, "pres_comissao"))
    b1, b2 = m.params["lider"], m.params["pres_comissao"]
    v = m.cov_params()
    ep = np.sqrt(v.loc["lider", "lider"] + v.loc["pres_comissao", "pres_comissao"] - 2 * v.loc["lider", "pres_comissao"])
    print(f"\n(a) À mão: theta^ = {br(b1, 4)} - {br(b2, 4)} = {br(b1 - b2, 4)};  Var = {br(v.loc['lider', 'lider'], 6)} + "
          f"{br(v.loc['pres_comissao', 'pres_comissao'], 6)} - 2 × ({br(v.loc['lider', 'pres_comissao'], 6)});  "
          f"ep = {br(ep, 4)};  t = {br((b1 - b2) / ep, 2)}")
    d8["lider_mais_pres"] = d8["lider"] + d8["pres_comissao"]
    mr = comum.mqo("apoiou_rp8 ~ na_base + lider + lider_mais_pres + apoio_gov + C(ano)", d8)
    print("(b) Reparametrizado: apoiou_rp8 = b0 + theta·lider + b2·(lider + pres_comissao) + ...")
    print("    " + comum.linha(mr, "lider", "theta (coef. de lider)"))
    tt = m.t_test("lider - pres_comissao = 0")
    print(f"(c) Pelo statsmodels, m.t_test('lider - pres_comissao = 0'): theta = {br(float(tt.effect[0]), 4)}, "
          f"ep = {br(float(tt.sd[0, 0]), 4)}, valor-p = {valor_p(float(tt.pvalue))}")
    leia("Os três caminhos dão o mesmo número. O da reparametrização é o do livro: como b1 = theta + b2, o modelo "
         "vira ... + theta·lider + b2·(lider + pres_comissao) + ..., e o coeficiente de lider passa a ser a "
         "diferença, com o erro-padrão certo, sem conta à mão.")
    lo, hi = mr.conf_int().loc["lider"]
    leia(f"Leitura: cada um, sozinho, é 'significativo' (t de {br(m.tvalues['lider'], 2)} e "
         f"{br(m.tvalues['pres_comissao'], 2)}). Mas a diferença entre eles, {pp(b1 - b2)}, tem valor-p "
         f"{valor_p(float(tt.pvalue))} e IC de {pp(lo)} a {pp(hi)}: não dá para dizer qual dos dois cargos pesa mais.")
    leia("Erro comum: 'o do líder é significativo e o do presidente também, e o do líder é maior, logo o líder pesa "
         "mais'. Dois coeficientes significativos não fazem uma diferença significativa. Para a hipótese D, os "
         "dados dizem que os dois cargos de comando entram mais na moeda de comissão que o deputado comum, não "
         "qual deles entra mais.")
    leia(f"A covariância entra na conta: aqui ela é {br(v.loc['lider', 'pres_comissao'], 6)}. Pequena, porque "
         "pouca gente é líder e presidente ao mesmo tempo; com regressores muito correlacionados ela pesa muito.")

    titulo("4.2 Os governos são diferentes? Bolsonaro × Lula 3, com interações")
    # Volta ao teste 2.3: o certo é estimar os dois governos JUNTOS e testar a diferença.
    d2 = comum.painel_exp2()
    regs = ["exec_pag", "na_base", "lider", "pres_comissao"]
    q = d2[(d2["ano"].between(2019, 2022) & d2["governo"].eq("Bolsonaro")) |
           (d2["ano"].between(2023, 2026) & d2["governo"].eq("Lula 3"))].copy()
    q["lula"] = q["governo"].eq("Lula 3").astype(int)
    f = "apoio_gov ~ " + " + ".join(regs + [f"{r}:lula" for r in regs]) + " + C(ano)"
    mi = comum.mqo(f, q)
    print("apoio_gov = ... + b1·frac_paga + theta·(frac_paga × lula) + (os controles e as interações deles) + dummies de ano")
    print(comum.linha(mi, "exec_pag", "frac_paga (Bolsonaro)"))
    print(comum.linha(mi, "exec_pag:lula", "theta = Lula 3 - Bolsonaro"))
    leia("A dummy lula vezes cada regressor deixa cada governo ter a sua inclinação (cap. 7 detalha). O coeficiente "
         "de frac_paga é a inclinação do Bolsonaro; o de frac_paga × lula é a DIFERENÇA Lula 3 - Bolsonaro, com o "
         "seu próprio erro-padrão. As dummies de ano já separam os interceptos dos dois governos.")
    leia(f"theta^ = {br(mi.params['exec_pag:lula'], 4)} com t = {br(mi.tvalues['exec_pag:lula'], 2)}: não rejeitamos "
         "ao nível de 5% que os dois governos tenham a mesma inclinação. No teste 2.3, tratando 0,3663 como número "
         "fixo, o t era -3,53 e a conclusão era a oposta. O erro-padrão da diferença é MAIOR que o de cada coeficiente, "
         "porque soma as duas incertezas.")

    print()
    p = {g: comum.painel_dia_metade(g) for g in ("Bolsonaro", "Lula 3")}
    q2 = p["Bolsonaro"].copy()
    q2["lula"] = 0
    q3 = p["Lula 3"].copy()
    q3["lula"] = 1
    qq = pd.concat([q2, q3], ignore_index=True)
    regs = ["apoio_gov", "na_base", "lider", "pres_comissao", "frac_ff", "frac_pix"]
    f2 = "dia_metade ~ " + " + ".join(regs + [f"{r}:lula" for r in regs]) + " + C(ano)"
    md = comum.mqo(f2, qq)
    print("dia_metade = ... + b1·apoio_gov + theta·(apoio_gov × lula) + ... (Lição 5.4 da pasta 01)")
    print(comum.linha(md, "apoio_gov", "apoio_gov (Bolsonaro)", 2))
    print(comum.linha(md, "apoio_gov:lula", "theta = Lula 3 - Bolsonaro", 2))
    leia(f"Votar 100% com o governo em vez de 0% antecipa a cota em {br(-md.params['apoio_gov'], 1)} dias no "
         f"Bolsonaro e {br(-(md.params['apoio_gov'] + md.params['apoio_gov:lula']), 1)} dias no Lula 3. A diferença, "
         f"{br(md.params['apoio_gov:lula'], 1)} dias, tem t = {br(md.tvalues['apoio_gov:lula'], 2)}: aqui os governos "
         "são diferentes. O elo entre fidelidade e o QUANDO do pagamento é mais forte no Lula 3.")
    leia("Hipótese A/B: com a cota fixa, o que sobra ao governo é a ordem da fila. Este é o coeficiente que o desenho "
         "6-c.1 quer explicar (DESENHO.md).")

    titulo("4.3 O pago ANTES da votação pesa mais que o pago DEPOIS? (Lição 6.3 da pasta 01)")
    v, _, _ = comum.deputado_votacao()
    v["pago_soma"] = v["pago_antes"] + v["pago_depois"]
    for nome, a in (("todas as votações", v),
                    ("Lula 3, votações-chave", v[v["governo"].eq("Lula 3") & v["chave"].eq(1)])):
        a = a.reset_index(drop=True)
        res = comum.tirar_medias(a, ["seguiu_gov", "pago_antes", "pago_soma", "na_base"], ["idVotacao", "deputado_id"])
        xs = ["pago_antes", "pago_soma", "na_base"]
        m1 = comum.mqo_residuos(res, "seguiu_gov", xs)
        m2 = comum.mqo_residuos(res, "seguiu_gov", xs, cov="cluster",
                                grupos=comum.codigos(a["deputado_id"], a["idVotacao"]))
        print(f"{nome} ({len(a)} linhas), seguiu_gov = theta·pago_antes + b_d·(antes + depois) + na_base + dummies:")
        print("    " + comum.linha(m1, "pago_antes", "theta, ep do cap. 4", 5))
        print("    " + comum.linha(m2, "pago_antes", "theta, ep agrupado", 5))
    leia("theta = b_antes - b_depois. O desenho do 'pagamento como moeda' prevê theta > 0: o dinheiro que chega "
         "ANTES do voto deveria pesar mais que o que chega depois (que não pode ter causado o voto).")
    leia("Os thetas são minúsculos (cerca de 0,0005 por R$ 1 milhão, isto é, 0,05 p.p.), e o do Lula 3 nas "
         "votações-chave tem até o sinal trocado. Com o erro-padrão do cap. 4, o de todas as votações parece "
         "significativo; agrupando por deputado e por votação (experimento 6), nenhum é. Não há sinal de que o "
         "pagamento individual ANTES do voto compre o voto.")


if __name__ == "__main__":
    main()
