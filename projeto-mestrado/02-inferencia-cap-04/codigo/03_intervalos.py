"""Experimento 3 do cap. 4 (seção 4.3): intervalos de confiança.

IC de 95% para bj: b^j ± c · ep(b^j), em que c é o valor crítico bilateral de 5% da t com n - k - 1 gl
(1,96 com n grande). Aqui: o IC passo a passo, como ele muda com o nível de confiança, e os ICs dos
principais coeficientes por governo, num gráfico.
"""
import matplotlib.pyplot as plt

import comum
from comum import br, leia, pp, titulo


def main():
    d2 = comum.painel_exp2()
    m = comum.mqo(comum.F_EXP2, d2)
    gl = int(m.df_resid)

    titulo("3.1 O IC de 95% de frac_paga, passo a passo (Lição 2.3 da pasta 01)")
    b, ep = m.params["exec_pag"], m.bse["exec_pag"]
    c = comum.valor_critico(0.05, gl)
    print(f"b^ = {br(b, 4)}; ep = {br(ep, 4)}; c = {br(c, 3)} (t com {gl} gl)")
    print(f"IC95 = {br(b, 4)} ± {br(c, 3)} × {br(ep, 4)} = [{br(b - c * ep, 4)}; {br(b + c * ep, 4)}]")
    leia(f"Em termos de 10 pontos a mais da cota paga: de {pp(0.1 * (b - c * ep))} a {pp(0.1 * (b + c * ep))} de apoio.")
    leia("Como ler: se repetíssemos a amostragem muitas vezes e calculássemos o intervalo em cada uma, 95% dos "
         "intervalos conteriam o b verdadeiro. Não é '95% de chance de b estar neste intervalo': b é fixo, o "
         "intervalo é que varia.")
    leia("Zero está fora do intervalo, e é exatamente o mesmo que rejeitar H0: b = 0 no teste bilateral de 5%. "
         "Todo valor dentro do IC é um H0 que o teste NÃO rejeitaria.")

    titulo("3.2 O nível de confiança e a largura")
    for nivel in (0.90, 0.95, 0.99):
        cc = comum.valor_critico(1 - nivel, gl)
        print(f"IC{int(nivel * 100)}: c = {br(cc, 3)}  [{br(b - cc * ep, 4)}; {br(b + cc * ep, 4)}]  largura = {br(2 * cc * ep, 4)}")
    leia("Mais confiança, intervalo mais largo. Não há almoço grátis: para errar menos vezes, é preciso dizer menos.")

    titulo("3.3 O que 'não significativo' quer dizer: o IC de pres_comissao")
    lo, hi = m.conf_int().loc["pres_comissao"]
    print(comum.linha(m, "pres_comissao"))
    leia(f"O IC vai de {pp(lo)} a {pp(hi)}. O teste não rejeitou zero, mas também não rejeitaria um efeito de "
         f"{pp(hi)}. A conclusão certa é: presidir comissão anda junto com algo entre {pp(lo)} e {pp(hi)} de apoio, "
         "e os dados não distinguem esses valores. 'Ausência de evidência não é evidência de ausência.'")

    titulo("3.4 ICs por governo: frac_paga → apoio (Lição 2.5) e apoio → dia_metade (Lição 5.4)")
    linhas = []
    for g, (a, bb) in comum.GOVERNOS_EXP2.items():
        q = d2[d2["ano"].between(a, bb) & d2["governo"].eq(g)]
        mg = comum.mqo(comum.F_EXP2, q)
        linhas.append(("frac_paga → apoio", g, mg, "exec_pag"))
    for g in comum.PERIODOS_DIA:
        q = comum.painel_dia_metade(g)
        mg = comum.mqo(comum.f_dia_metade(q), q)
        linhas.append(("apoio → dia_metade", g, mg, "apoio_gov"))
    for nome, g, mg, t in linhas:
        print(f"{nome:20s} {g:10s} " + comum.linha(mg, t, t, casas=2 if t == "apoio_gov" else 4)[27:])
    leia("frac_paga → apoio: os três intervalos ficam acima de zero. O do Temer quase encosta no zero e nem toca o "
         "do Bolsonaro; os do Bolsonaro e do Lula 3 se sobrepõem. Parece haver diferença, mas comparar intervalos a olho engana: o teste "
         "certo é o da diferença (experimento 4).")
    leia("apoio → dia_metade (com o caminho do dinheiro no modelo): os três intervalos ficam abaixo de zero. O do "
         "Lula 3 fica inteiro abaixo dos outros dois.")

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, nome, unid in ((axes[0], "frac_paga → apoio", "coeficiente de frac_paga (apoio, 0 a 1)"),
                           (axes[1], "apoio → dia_metade", "coeficiente de apoio_gov (dias)")):
        sel = [x for x in linhas if x[0] == nome]
        for i, (_, g, mg, t) in enumerate(sel):
            lo, hi = mg.conf_int().loc[t]
            ax.errorbar(mg.params[t], i, xerr=[[mg.params[t] - lo], [hi - mg.params[t]]], fmt="o", color="#4c72b0", capsize=4)
        ax.axvline(0, color="black", lw=0.8)
        ax.set_yticks(range(len(sel)))
        ax.set_yticklabels([x[1] for x in sel])
        ax.set_xlabel(unid)
        ax.set_title(nome)
    fig.suptitle("Coeficientes e intervalos de confiança de 95% (erro-padrão do cap. 4)", fontsize=10)
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig3_intervalos.png", dpi=150)
    print("Figura gravada em resultados/fig3_intervalos.png")

    titulo("3.5 O IC de um efeito grande: o líder e os pedidos de emenda de comissão da saúde (Lição 3.4)")
    s = comum.carregar_painel()
    s = s[s["rp8_saude_mi"].notna() & (s["n_votos"] >= comum.MIN_VOTOS_ANO)].drop_duplicates(["deputado_id", "ano"])
    ms = comum.mqo(f"rp8_saude_mi ~ {comum.CONTROLES} + apoio_gov", s[s["ano"].eq(2025)])
    print(comum.linha(ms, "lider", "lider (2025)", 2))
    lo, hi = ms.conf_int().loc["lider"]
    leia(f"Mesmo no pior caso do intervalo, o líder pediu R$ {br(lo, 1)} milhões a mais que um deputado comum; no melhor, "
         f"R$ {br(hi, 1)} milhões. O pedido mediano é de R$ 5 milhões: o IC inteiro é 'grande'. Esse é um resultado "
         "que resiste à incerteza amostral (mas veja o experimento 6: este erro-padrão supõe variância constante).")


if __name__ == "__main__":
    main()
