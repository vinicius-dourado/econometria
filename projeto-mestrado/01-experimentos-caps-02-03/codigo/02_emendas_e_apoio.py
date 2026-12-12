"""Experimento 2 (hipóteses A e B): deputados com mais emendas executadas votam mais com o governo?

Ferramentas: regressão simples em nível e em log (cap. 2), regressão múltipla, viés de variável
omitida e a "parcialização" (teorema de Frisch-Waugh-Lovell, cap. 3).
Unidade: deputado × ano, 2015 a 2026, só deputados com código de autor ligado.
"""
import matplotlib.pyplot as plt
import numpy as np

import comum
from comum import br, leia, pct, pp, titulo


def main():
    d = comum.carregar_painel()
    d = d[(d["ano"] >= comum.ANO_EC86) & (d["n_votos"] >= comum.MIN_VOTOS_ANO) & (d["autor_ligado"] == 1)].copy()
    print(f"Amostra: {len(d)} deputado × ano, {d['deputado_id'].nunique()} deputados, 2015-2026")

    titulo("2.1 Regressão simples: apoio_gov = b0 + b1·emendas_mi + u")
    s = comum.mqo("apoio_gov ~ emendas_mi", d)
    print(comum.tabela_coef({"simples": s}, ["Intercept", "emendas_mi"]))
    b1 = s.params["emendas_mi"]
    leia(f"b1 = {br(b1, 4)}: cada R$ 1 milhão a mais empenhado nas emendas do deputado no ano anda junto com "
         f"{pp(b1, 2)} de apoio ao governo. Para R$ 5 milhões (perto da média), {pp(5 * b1, 1)}.")
    leia(f"R² = {br(s.rsquared)}: as emendas, sozinhas, quase não explicam quem apoia o governo.")

    titulo("2.2 Forma funcional nível-log: apoio_gov = b0 + b1·log(emendas_mi) + u (só quem tem emenda > 0)")
    d1 = d[d["emendas_mi"] > 0].copy()
    d1["log_emendas"] = np.log(d1["emendas_mi"])
    sl = comum.mqo("apoio_gov ~ log_emendas", d1)
    print(comum.tabela_coef({"nível-log": sl}, ["Intercept", "log_emendas"]))
    leia(f"Em nível-log, b1/100 é a variação de y para 1% a mais de x: 10% a mais de emendas andam junto com "
         f"{pp(sl.params['log_emendas'] * 0.10, 2)} de apoio (b1 × 0,10).")

    titulo("2.3 Regressão múltipla: mantendo base, liderança e comissão constantes")
    m1 = comum.mqo("apoio_gov ~ emendas_mi + na_base", d)
    m2 = comum.mqo("apoio_gov ~ emendas_mi + na_base + lider + pres_comissao", d)
    termos = ["emendas_mi", "na_base", "lider", "pres_comissao"]
    print(comum.tabela_coef({"simples": s, "+ base": m1, "+ cargos": m2}, termos))
    leia(f"Com a base constante, o coeficiente das emendas passa de {br(b1, 4)} para {br(m1.params['emendas_mi'], 4)}.")
    corr = d[["emendas_mi", "na_base"]].corr().iloc[0, 1]
    leia(f"Correlação entre emendas e na_base: {br(corr)}. Se ela é positiva e na_base aumenta o apoio, a "
         "regressão simples dá às emendas um pouco do efeito de estar na base (viés para cima); se negativa, o contrário.")

    titulo("2.4 O problema do tempo: anos com mais emendas são anos de menos apoio?")
    a = d.groupby("ano")[["apoio_gov", "emendas_mi"]].mean()
    print(a.round(3).to_string())
    leia(f"Correlação entre as médias anuais: {br(a.corr().iloc[0, 1])}. Em 2025 e 2026 o valor empenhado "
         "dobra (cota maior e carga mais completa dos dados) e o apoio ao governo Lula 3 cai. A regressão "
         "simples mistura a comparação entre deputados com essa comparação entre anos.")

    titulo("2.5 Comparando deputados dentro do mesmo ano (uma dummy por ano, prévia do cap. 7)")
    m3 = comum.mqo("apoio_gov ~ emendas_mi + na_base + lider + pres_comissao + C(ano)", d)
    print(comum.tabela_coef({"+ cargos": m2, "+ ano": m3}, termos))
    b3 = m3.params["emendas_mi"]
    leia(f"Dentro do mesmo ano, R$ 1 milhão a mais anda junto com {pp(b3, 2)} de apoio, com base, liderança e "
         "comissão constantes. Isto ainda é correlação: a direção pode ser a inversa (o governo paga quem "
         "já apoia), e falta a ideologia do deputado.")

    titulo("2.6 Parcialização (Frisch-Waugh-Lovell): o b1 da múltipla é uma regressão simples")
    r = comum.mqo("emendas_mi ~ na_base + lider + pres_comissao + C(ano)", d)
    d["emendas_resid"] = r.resid
    fwl = comum.mqo("apoio_gov ~ emendas_resid", d)
    print(f"b1 da múltipla (2.5):                       {br(b3, 6)}")
    print(f"b1 de apoio_gov ~ resíduo das emendas:       {br(fwl.params['emendas_resid'], 6)}")
    leia("Os dois são iguais. O resíduo é a parte das emendas que NÃO é explicada por base, cargos e ano. A "
         "múltipla usa só essa parte para estimar o efeito: é isso que 'manter o resto constante' quer dizer.")

    titulo("2.7 Só nas votações em que partido e governo divergem (apoio_div)")
    dd = d[d["n_div"] >= comum.MIN_VOTOS_ANO // 2]
    m4 = comum.mqo("apoio_div ~ emendas_mi + na_base + lider + pres_comissao + C(ano)", dd)
    print(comum.tabela_coef({"apoio_div": m4}, termos))
    leia(f"Na votação divergente, seguir o governo é desobedecer o partido. Média de apoio_div: "
         f"{pct(dd['apoio_div'].mean())}. Coeficiente das emendas: {pp(m4.params['emendas_mi'], 2)} por R$ 1 milhão.")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(d["emendas_resid"], d["apoio_gov"], s=4, alpha=0.25)
    xs = np.linspace(d["emendas_resid"].min(), d["emendas_resid"].max(), 50)
    ax.plot(xs, fwl.params["Intercept"] + fwl.params["emendas_resid"] * xs, color="tab:red")
    ax.set_xlabel("emendas (R$ mi) depois de tirar base, cargos e ano (resíduo)")
    ax.set_ylabel("apoio ao governo")
    ax.set_title("Parcialização: a inclinação é o b1 da regressão múltipla")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig2_parcializacao.png", dpi=150)
    print("Figura gravada em resultados/fig2_parcializacao.png")


if __name__ == "__main__":
    main()
