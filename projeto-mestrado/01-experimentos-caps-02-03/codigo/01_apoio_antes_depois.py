"""Experimento 1 (hipótese A): o apoio ao governo caiu depois da EC 86/2015?

Ferramentas: regressão simples com uma variável binária (= diferença de médias, cap. 2),
regressão múltipla e a fórmula do viés de variável omitida (cap. 3).
Unidade: deputado × ano, 2007 a 2026.
"""
import matplotlib.pyplot as plt

import comum
from comum import br, leia, pct, pp, titulo


def main():
    d = comum.carregar_painel()
    d = d[d["n_votos"] >= comum.MIN_VOTOS_ANO].copy()
    d["pos_ec86"] = (d["ano"] >= comum.ANO_EC86).astype(int)

    titulo("1.1 Médias de apoio ao governo antes e depois da EC 86")
    m = d.groupby("pos_ec86")["apoio_gov"].agg(["mean", "size"])
    print(m.rename(index={0: "2007-2014", 1: "2015-2026"}).round(3).to_string())
    antes, depois = m.loc[0, "mean"], m.loc[1, "mean"]
    leia(f"Antes de 2015, o deputado médio votou com o governo em {pct(antes)} das votações; "
         f"depois, em {pct(depois)}. A diferença bruta é {pp(depois - antes)}.")

    titulo("1.2 A mesma diferença como regressão simples: apoio_gov = b0 + b1·pos_ec86 + u")
    rls = comum.mqo("apoio_gov ~ pos_ec86", d)
    print(comum.tabela_coef({"simples": rls}, ["Intercept", "pos_ec86"]))
    leia(f"b0 = {br(rls.params['Intercept'])} é a média de antes (pos_ec86 = 0).")
    leia(f"b1 = {br(rls.params['pos_ec86'])} é a diferença depois − antes: {pp(rls.params['pos_ec86'])}. "
         "Com x binário, a reta de MQO só liga duas médias.")
    leia(f"R² = {br(rls.rsquared)}: o período explica {pct(rls.rsquared)} da variação do apoio entre "
         "deputados e anos. Quase toda a variação está dentro de cada período.")

    titulo("1.3 Regressão múltipla: mantendo constante se o partido estava na base")
    rlm = comum.mqo("apoio_gov ~ pos_ec86 + na_base", d)
    print(comum.tabela_coef({"simples": rls, "múltipla": rlm}, ["Intercept", "pos_ec86", "na_base"]))
    b_base = rlm.params["na_base"]
    leia(f"na_base = {br(b_base)}: um deputado cujo partido tem ministério o ano todo (na_base = 1) "
         f"vota com o governo {pp(b_base)} a mais do que um de partido fora do gabinete, no mesmo período.")
    leia(f"Com a base constante, a diferença depois − antes vira {pp(rlm.params['pos_ec86'])} "
         f"(era {pp(rls.params['pos_ec86'])}).")

    titulo("1.4 A fórmula do viés de variável omitida, conferida nos números")
    aux = comum.mqo("na_base ~ pos_ec86", d)
    delta = aux.params["pos_ec86"]
    print(f"b1 simples                          = {br(rls.params['pos_ec86'], 4)}")
    print(f"b1 múltipla                         = {br(rlm.params['pos_ec86'], 4)}")
    print(f"b2 (na_base) × delta (na_base ~ pos) = {br(b_base, 4)} × {br(delta, 4)} = {br(b_base * delta, 4)}")
    print(f"soma b1 múltipla + b2·delta          = {br(rlm.params['pos_ec86'] + b_base * delta, 4)}")
    leia(f"delta = {br(delta)}: depois de 2015, a fração média de votos com o partido na base caiu "
         f"{pp(-delta)} (o governo Bolsonaro quase não teve partidos no ministério).")
    leia("A regressão simples atribuía à EC 86 uma parte da queda que vem de haver menos deputados da base. "
         "Como b2 > 0 e delta < 0, o viés da simples é negativo: ela exagera a queda.")

    titulo("1.5 O que a variável pos_ec86 realmente mistura: médias por governo")
    g = d.groupby("governo", sort=False).agg(anos=("ano", lambda s: f"{s.min()}-{s.max()}"),
                                             apoio=("apoio_gov", "mean"), na_base=("na_base", "mean"),
                                             n=("apoio_gov", "size"))
    print(g.round(3).to_string())
    leia("Todo governo depois de 2015 está inteiro no 'depois', e todo governo antes, no 'antes'. Por isso não "
         "dá para separar a EC 86 da troca de governo: com uma dummy por governo, pos_ec86 seria uma "
         "combinação exata delas (colinearidade perfeita, hipótese RLM.3). O 'efeito' do período é, no "
         "máximo, uma descrição.")

    titulo("1.6 Figura: apoio médio por ano, com os choques")
    a = d.groupby("ano")[["apoio_gov", "na_base"]].mean()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(a.index, a["apoio_gov"], "o-", label="apoio ao governo (média dos deputados)")
    ax.plot(a.index, a["na_base"], "s--", color="gray", label="fração na base (partido com ministério)")
    for ano, rot in [(2015, "EC 86"), (2020, "EC 100 / RP-9"), (2023, "fim do RP-9"), (2024.6, "STF suspende")]:
        ax.axvline(ano, color="tab:red", lw=0.8, ls=":")
        ax.text(ano, 0.02, rot, rotation=90, fontsize=8, color="tab:red", va="bottom")
    ax.set_ylim(0, 1)
    ax.set_xticks(range(2007, 2027, 2))
    ax.set_xlabel("ano")
    ax.set_ylabel("fração")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title("Apoio ao governo na Câmara, votações nominais de Plenário, 2007-2026")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig1_apoio_por_ano.png", dpi=150)
    print("Figura gravada em resultados/fig1_apoio_por_ano.png")


if __name__ == "__main__":
    main()
