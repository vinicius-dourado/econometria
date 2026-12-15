"""Experimento 5 do cap. 4 (seção 4.5): testar várias restrições ao mesmo tempo, com o teste F.

H0 com q restrições (por exemplo, q coeficientes iguais a zero). Estima-se o modelo irrestrito (todos os
regressores) e o restrito (com H0 imposta) e compara-se a soma dos quadrados dos resíduos:

    F = [(SQR_r - SQR_ir) / q] / [SQR_ir / (n - k - 1)]  ~  F(q, n - k - 1) sob H0.

Se y é o mesmo nos dois modelos, dá para usar o R²: F = [(R²_ir - R²_r) / q] / [(1 - R²_ir) / (n - k - 1)].
"""
from scipy import stats

import comum
from comum import br, leia, titulo, valor_p


def conta_f(ir, r, q):
    """O F das duas formas e o valor-p, a partir do modelo irrestrito (ir) e do restrito (r)."""
    gl = ir.df_resid
    f_sqr = ((r.ssr - ir.ssr) / q) / (ir.ssr / gl)
    f_r2 = ((ir.rsquared - r.rsquared) / q) / ((1 - ir.rsquared) / gl)
    return f_sqr, f_r2, stats.f.sf(f_sqr, q, gl), gl


def main():
    d2 = comum.painel_exp2()
    ir = comum.mqo(comum.F_EXP2, d2)

    titulo("5.1 Os cargos importam? H0: b_lider = 0 e b_pres_comissao = 0 (q = 2), no modelo da Lição 2.3")
    r = comum.mqo("apoio_gov ~ exec_pag + na_base + C(ano)", d2)
    f_sqr, f_r2, p, gl = conta_f(ir, r, 2)
    c = stats.f.ppf(0.95, 2, gl)
    print(f"irrestrito: SQR = {br(ir.ssr, 3)}, R² = {br(ir.rsquared, 4)}  |  restrito (sem os cargos): SQR = {br(r.ssr, 3)}, "
          f"R² = {br(r.rsquared, 4)}  |  n - k - 1 = {int(gl)}")
    print(f"F pela SQR = [({br(r.ssr, 3)} - {br(ir.ssr, 3)}) / 2] / [{br(ir.ssr, 3)} / {int(gl)}] = {br(f_sqr, 2)}")
    print(f"F pelo R²  = [({br(ir.rsquared, 4)} - {br(r.rsquared, 4)}) / 2] / [(1 - {br(ir.rsquared, 4)}) / {int(gl)}] = {br(f_r2, 2)}")
    ft = ir.f_test("lider = 0, pres_comissao = 0")
    print(f"valor crítico de 5% da F(2, {int(gl)}) = {br(c, 2)};  valor-p = {valor_p(p)};  "
          f"conferindo com m.f_test: F = {br(float(ft.fvalue), 2)}, valor-p = {valor_p(float(ft.pvalue))}")
    leia(f"Tirar os cargos aumenta a SQR (o modelo erra mais). O F mede se esse aumento é grande demais para ser "
         f"acaso: {br(f_sqr, 2)} > {br(c, 2)}, rejeitamos H0. Os cargos, juntos, importam.")
    leia(f"No teste t, lider tinha t = {br(ir.tvalues['lider'], 2)} e pres_comissao, t = "
         f"{br(ir.tvalues['pres_comissao'], 2)}. O F conjunto é 'puxado' pelo líder. Rejeitar H0 conjunta diz que "
         "PELO MENOS UM dos coeficientes é diferente de zero, não que todos são.")
    leia("Repare que o R² sobe pouquíssimo com os cargos e mesmo assim o F rejeita: com milhares de observações, "
         "pequenas melhoras de ajuste já são detectáveis. De novo: significância estatística não é tamanho.")

    titulo("5.2 Muitas restrições: as dummies de ano (q = 11) e de partido")
    anos = [t for t in ir.params.index if t.startswith("C(ano)")]
    fa = ir.f_test(" = 0, ".join(anos) + " = 0")
    print(f"H0: as {len(anos)} dummies de ano = 0  ->  F = {br(float(fa.fvalue), 1)}, valor-p = {valor_p(float(fa.pvalue))}")
    leia("O apoio médio muda de um ano para o outro (governos, pautas e bases diferentes): as dummies de ano "
         "ficam no modelo. Elas são o 'tudo o mais' que é comum a todos os deputados num ano.")
    print()
    print(f"{'governo':10s} {'apoio_gov sem partido':>24s} {'com dummies de partido':>24s} {'q':>4s} {'F partidos':>11s} {'valor-p':>9s}")
    for g in comum.PERIODOS_DIA:
        q = comum.painel_dia_metade(g)
        m0 = comum.mqo(comum.f_dia_metade(q), q)
        m1 = comum.mqo(comum.f_dia_metade(q, " + C(partido)"), q)
        partidos = [t for t in m1.params.index if t.startswith("C(partido)")]
        fp = m1.f_test(" = 0, ".join(partidos) + " = 0")
        print(f"{g:10s} {br(m0.params['apoio_gov'], 1):>11s} (t {br(m0.tvalues['apoio_gov'], 1):>5s})"
              f"   {br(m1.params['apoio_gov'], 1):>11s} (t {br(m1.tvalues['apoio_gov'], 1):>5s})"
              f" {len(partidos):>6d} {br(float(fp.fvalue), 2):>11s} {valor_p(float(fp.pvalue)):>9s}")
    leia("y = dia em que o deputado chegou à metade da cota paga no ano (Lição 5.4 da pasta 01). H0: o partido não "
         "importa para a ordem da fila, dado o apoio, os cargos e o caminho do dinheiro.")
    leia("Temer: o F não rejeita H0 e o apoio individual continua pesando. Bolsonaro: o partido importa muito "
         "(F rejeita) e, dentro do partido, o apoio individual deixa de pesar: a fila era organizada por partido. "
         "Lula 3: o partido importa E o apoio individual continua pesando dentro do partido.")
    leia("Para a hipótese B (com quem o governo negocia), esse par de testes é mais informativo que qualquer t "
         "isolado: ele separa a troca COLETIVA (partido) da INDIVIDUAL (deputado). O experimento 6 mostra que a "
         "conclusão do Bolsonaro e do Lula 3 sobrevive ao erro-padrão agrupado.")

    titulo("5.3 O mesmo efeito nos três governos? H0: inclinações iguais (q = 2)")
    g = d2[(d2["ano"].between(2016, 2018) & d2["governo"].eq("Temer")) |
           (d2["ano"].between(2019, 2022) & d2["governo"].eq("Bolsonaro")) |
           (d2["ano"].between(2023, 2026) & d2["governo"].eq("Lula 3"))].copy()
    g["bolso"] = g["governo"].eq("Bolsonaro").astype(int)
    g["lula"] = g["governo"].eq("Lula 3").astype(int)
    regs = ["exec_pag", "na_base", "lider", "pres_comissao"]
    f = "apoio_gov ~ " + " + ".join(regs + [f"{x}:{h}" for x in regs for h in ("bolso", "lula")]) + " + C(ano)"
    mg = comum.mqo(f, g)
    for t, nome in (("exec_pag", "frac_paga (Temer)"), ("exec_pag:bolso", "Bolsonaro - Temer"), ("exec_pag:lula", "Lula 3 - Temer")):
        print(comum.linha(mg, t, nome))
    fi = mg.f_test("exec_pag:bolso = 0, exec_pag:lula = 0")
    print(f"H0: exec_pag:bolso = 0 e exec_pag:lula = 0  ->  F = {br(float(fi.fvalue), 2)}, valor-p = {valor_p(float(fi.pvalue))}")
    leia("H0 diz que o elo entre receber a cota e votar com o governo é o mesmo nos três governos. Rejeitar quer "
         "dizer que pelo menos um governo é diferente; o 4.2 já mostrou que Bolsonaro e Lula 3 não se distinguem "
         "bem entre si, então a diferença está no Temer (antes da cota começar a ser paga quase toda no ano).")
    leia("Este é o formato do teste da hipótese A no desenho: o efeito mudou depois de uma regra nova? Mas aqui a "
         "comparação mistura regra, governo e Congresso. O DESENHO.md discute como separar.")

    titulo("5.4 A significância geral da regressão e F = t²")
    d = comum.carregar_painel()
    d9 = d[d["ano"].between(*comum.ANOS_RP9) & (d["n_votos"] >= comum.MIN_VOTOS_ANO)].copy()
    d9["apoiou_rp9"] = (d9["apoios_rp9"] > 0).astype(int)
    m9 = comum.mqo("apoiou_rp9 ~ na_base + lider + pres_comissao + apoio_gov + C(ano)", d9)
    k, gl9 = int(m9.df_model), m9.df_resid
    f_geral = (m9.rsquared / k) / ((1 - m9.rsquared) / gl9)
    print(f"Quem apoiou emenda de relator (RP-9, 2020-22): R² = {br(m9.rsquared, 4)}, k = {k}, n - k - 1 = {int(gl9)}")
    print(f"F = (R² / k) / ((1 - R²) / (n - k - 1)) = {br(f_geral, 2)};  o statsmodels mostra F = {br(m9.fvalue, 2)}, "
          f"valor-p = {valor_p(m9.f_pvalue)}")
    leia("H0: TODOS os coeficientes (menos o intercepto) são zero, isto é, nenhum regressor ajuda a prever y. É o F "
         "que aparece no rodapé de toda regressão. Rejeitar é o mínimo; um R² de 4% mostra que quase tudo o que "
         "decide quem apoiou emenda de relator está fora do modelo.")
    ft = ir.f_test("pres_comissao = 0")
    print(f"\nH0: b_pres_comissao = 0 na Lição 2.3: t = {br(ir.tvalues['pres_comissao'], 4)}, t² = "
          f"{br(ir.tvalues['pres_comissao'] ** 2, 4)}, F = {br(float(ft.fvalue), 4)}")
    leia("Com uma só restrição, F = t² e os valores-p são iguais (contra a alternativa bilateral).")


if __name__ == "__main__":
    main()
