"""Experimento 2 do cap. 4 (seção 4.2): o teste t.

Para testar H0: bj = a, calcula-se t = (b^j - a) / ep(b^j) e compara-se com o valor crítico da t de Student
com n - k - 1 graus de liberdade (ou se calcula o valor-p). Aqui, nos modelos da pasta 01:
- bilateral: a EC 86 mudou o apoio, com a base constante? (Experimento 1)
- unilateral: receber mais da cota anda junto com MAIS apoio? (Experimento 2)
- contra um valor diferente de zero;
- significância estatística × significância econômica, com n = 1 milhão e com n = 12.
"""
import numpy as np
from scipy import stats

import comum
from comum import br, leia, pp, titulo, valor_p


def main():
    titulo("2.1 Teste bilateral, passo a passo: apoio_gov = b0 + b1·pos_ec86 + b2·na_base + u")
    d = comum.painel_exp1()
    m = comum.mqo(comum.F_EXP1, d)
    n, k = int(m.nobs), int(m.df_model)
    gl = n - k - 1
    print(comum.linha(m, "pos_ec86"))
    print(comum.linha(m, "na_base"))
    # o erro-padrão pela fórmula do cap. 3: ep(b^1) = sigma^ / raiz(SQT1 · (1 - R²1))
    sig = np.sqrt(m.ssr / gl)
    sqt1 = ((d["pos_ec86"] - d["pos_ec86"].mean()) ** 2).sum()
    r2_1 = comum.mqo("pos_ec86 ~ na_base", d).rsquared
    ep = sig / np.sqrt(sqt1 * (1 - r2_1))
    t = m.params["pos_ec86"] / ep
    c = comum.valor_critico(0.05, gl)
    p = 2 * stats.t.sf(abs(t), gl)
    print(f"\nPasso a passo:  sigma^ = raiz(SQR / gl) = raiz({br(m.ssr, 1)} / {gl}) = {br(sig, 4)}")
    print(f"                SQT de pos_ec86 = {br(sqt1, 1)};  R² de pos_ec86 ~ na_base = {br(r2_1, 4)}")
    print(f"                ep(b^1) = {br(sig, 4)} / raiz({br(sqt1, 1)} × (1 - {br(r2_1, 4)})) = {br(ep, 5)}")
    print(f"                t = {br(m.params['pos_ec86'], 4)} / {br(ep, 5)} = {br(t, 2)}")
    print(f"                valor crítico bilateral de 5% com {gl} gl = {br(c, 3)};  valor-p = 2·P(T > |t|) = {br(p, 4)}")
    leia(f"H0: b1 = 0 (com a base constante, o apoio não mudou depois de 2015). |t| = {br(t, 2)} > {br(c, 2)}: "
         f"rejeitamos H0 ao nível de 5%. O valor-p ({br(p, 3)}) é a probabilidade de um |t| pelo menos desse tamanho "
         "se H0 fosse verdadeira.")
    leia(f"O que rejeitamos: que o apoio, com a base constante, fosse igual antes e depois. O número em si é pequeno: "
         f"{pp(m.params['pos_ec86'])}. E o teste não diz por que mudou (a pasta 01 mostra que a dummy é a troca de governo).")
    leia("A fórmula mostra de onde vem a precisão: sigma^ pequeno (modelo que erra pouco), SQT grande (x que varia "
         "muito) e R²j pequeno (x pouco explicado pelos outros regressores). É a fórmula da variância do cap. 3, "
         "agora com sigma estimado.")

    titulo("2.2 Teste unilateral: H0: b1 <= 0 contra H1: b1 > 0 (Lição 2.3 da pasta 01)")
    d2 = comum.painel_exp2()
    m2 = comum.mqo(comum.F_EXP2, d2)
    gl2 = int(m2.df_resid)
    c1 = comum.valor_critico(0.05, gl2, bilateral=False)
    t2 = m2.tvalues["exec_pag"]
    print(comum.linha(m2, "exec_pag", "frac_paga"))
    print(f"valor crítico unilateral de 5% = {br(c1, 3)};  valor-p unilateral = P(T > t) = {valor_p(stats.t.sf(t2, gl2))}")
    leia("A teoria da troca prevê um sinal: mais da cota paga, mais apoio. Então a alternativa é unilateral, e o valor "
         f"crítico cai de 1,96 para {br(c1, 3)}. Aqui não faz diferença: t = {br(t2, 2)} passa qualquer um.")
    leia("A alternativa tem de ser escolhida ANTES de olhar o sinal do coeficiente. Escolher unilateral depois de ver "
         "o b^ é uma forma de dobrar o erro tipo I.")
    print()
    for termo in ("na_base", "lider", "pres_comissao"):
        print(comum.linha(m2, termo))
    leia(f"pres_comissao: b = {br(m2.params['pres_comissao'], 4)} com t = {br(m2.tvalues['pres_comissao'], 2)}. Não "
         "rejeitamos H0: b = 0. Isso NÃO prova que presidir comissão não importa: o intervalo de confiança (no "
         "experimento 3) mostra quais valores continuam compatíveis com os dados.")

    titulo("2.3 Testando contra outro valor: o coeficiente do Lula 3 é igual a 0,3663 (o número do Bolsonaro)?")
    q = d2[d2["ano"].between(*comum.GOVERNOS_EXP2["Lula 3"]) & d2["governo"].eq("Lula 3")]
    m3 = comum.mqo(comum.F_EXP2, q)
    a = 0.3663
    t3 = (m3.params["exec_pag"] - a) / m3.bse["exec_pag"]
    print(comum.linha(m3, "exec_pag", "frac_paga (Lula 3)"))
    print(f"t = (b^ - {br(a, 4)}) / ep = ({br(m3.params['exec_pag'], 4)} - {br(a, 4)}) / {br(m3.bse['exec_pag'], 4)} = {br(t3, 2)}; "
          f"valor-p bilateral = {valor_p(2 * stats.t.sf(abs(t3), m3.df_resid))}")
    leia("Para H0: bj = a, o t é (b^j - a)/ep. O statsmodels só mostra o t de H0: bj = 0; para outro valor, a conta "
         "é nossa.")
    leia("Mas aqui há uma armadilha: 0,3663 também foi ESTIMADO, com erro. Tratar como número fixo ignora metade da "
         "incerteza. O teste certo de 'os dois governos são iguais' é o da seção 4.4 (experimento 4).")

    titulo("2.4 Significância estatística × significância econômica")
    v, _, _ = comum.deputado_votacao()
    res = comum.tirar_medias(v, ["seguiu_gov", "pago_antes", "pago_depois", "na_base"], ["idVotacao", "deputado_id"])
    mp = comum.mqo_residuos(res, "seguiu_gov", ["pago_depois", "na_base"])
    print(f"(a) Deputado × votação, {len(v)} linhas, com dummies de votação e de deputado (Lição 6.3 da pasta 01):")
    print("    " + comum.linha(mp, "pago_depois", "pago DEPOIS (placebo)", 5))
    leia(f"Com 1,1 milhão de linhas, o erro-padrão é minúsculo e o placebo dá t = {br(mp.tvalues['pago_depois'], 1)}: "
         f"'estatisticamente significativo'. Mas o tamanho é {pp(mp.params['pago_depois'], 2)} por R$ 1 milhão: "
         "nada, em termos políticos. E, como o pagamento DEPOIS não pode causar o voto, o t grande é um aviso de que "
         "o erro-padrão da fórmula está errado aqui (experimento 6).")
    a4 = comum.anual_exp4().dropna(subset=["frac_discr"])
    m4 = comum.mqo("apoio_gov ~ frac_discr", a4)
    print(f"(b) Apoio médio por ano contra a fatia discricionária das emendas (Experimento 4 da pasta 01, n = {int(m4.nobs)}):")
    print("    " + comum.linha(m4, "frac_discr"))
    leia(f"Com n = {int(m4.nobs)}, o intervalo vai de um efeito negativo grande a um positivo: os dados não dizem nada. "
         "'Não significativo' aqui quer dizer 'não sabemos', não 'não tem efeito'.")
    leia("Regra do cap. 4: olhe primeiro o TAMANHO do coeficiente e a sua unidade; depois o t. Um t grande com efeito "
         "minúsculo e um efeito grande com t pequeno pedem leituras diferentes.")


if __name__ == "__main__":
    main()
