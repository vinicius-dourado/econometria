"""Experimento 3 (hipóteses B e D): para quem o governo paga mais rápido, e quem entra nas moedas
discricionárias (emendas de relator e de comissão)?

Ferramentas: regressão múltipla estimada separadamente em cada governo, comparação de coeficientes
e de R² (cap. 3), e um y binário (modelo de probabilidade linear, prévia do cap. 7).
Aqui a emenda é o y: a pergunta é para quem o dinheiro vai, não o efeito dele sobre o voto.
Unidade: deputado × ano.
"""
import matplotlib.pyplot as plt

import comum
from comum import br, leia, pct, pp, titulo

# No primeiro ano da legislatura (2015, 2019, 2023) as emendas pagas são da legislatura anterior: os
# estreantes não têm emenda. Esses anos ficam fora das regressões da fração paga.
PRIMEIROS_ANOS = (2015, 2019, 2023)
PERIODOS = {"Temer": (2016, 2018), "Bolsonaro": (2020, 2022), "Lula 3": (2024, 2026)}
X = "na_base + lider + pres_comissao + apoio_gov"


def main():
    d = comum.carregar_painel()
    d = d[(d["ano"] >= comum.ANO_EC86) & (d["n_votos"] >= comum.MIN_VOTOS_ANO)].copy()
    d["exec_pag"] = d["pago_mi"] / d["autorizado_mi"].where(d["autorizado_mi"] > 0)

    titulo("3.1 A desigualdade da fração paga entre deputados, por ano")
    disp = d.dropna(subset=["exec_pag"]).groupby("ano")["exec_pag"].agg(media="mean", dp="std")
    disp["coef_variacao"] = disp["dp"] / disp["media"]
    print(disp.round(3).to_string())
    leia("Coeficiente de variação = desvio-padrão ÷ média. Ele compara a desigualdade entre anos com médias diferentes.")
    leia(f"Ele cai de {br(disp.loc[2016:2018, 'coef_variacao'].mean(), 2)} (média 2016-18) para "
         f"{br(disp.loc[2020:2022, 'coef_variacao'].mean(), 2)} (2020-22) e {br(disp.loc[2023:2025, 'coef_variacao'].mean(), 2)} "
         "(2023-25): com a impositividade amadurecendo, quase todos recebem quase tudo dentro do ano. 2026 ainda "
         "está em curso, por isso a fração paga é menor e mais desigual.")

    titulo("3.2 frac_paga = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + dummies de ano + u")
    r = d[~d["ano"].isin(PRIMEIROS_ANOS)].dropna(subset=["exec_pag"])
    mods = {g: comum.mqo(f"exec_pag ~ {X} + C(ano)", r[r["ano"].between(a, b)]) for g, (a, b) in PERIODOS.items()}
    termos = ["na_base", "lider", "pres_comissao", "apoio_gov"]
    print(comum.tabela_coef(mods, termos))
    for g, m in mods.items():
        leia(f"{g}: votar 100% com o governo em vez de 0% anda junto com {pp(m.params['apoio_gov'])} a mais da cota "
             f"paga no ano; estar na base, {pp(m.params['na_base'])}; ser líder, {pp(m.params['lider'])}.")
    sem26 = comum.mqo(f"exec_pag ~ {X} + C(ano)", r[r["ano"].between(2024, 2025)])
    leia(f"Cuidado com o Lula 3: sem 2026 (ano em curso, com o pagamento ainda acontecendo), o coeficiente de "
         f"apoio_gov vira {pp(sem26.params['apoio_gov'])} e o R² cai para {br(sem26.rsquared)}. O padrão da coluna "
         "vem quase todo de 2026: até a data da extração, quem vota com o governo tinha recebido uma fração maior da cota no ano eleitoral. Isso aponta para o canal do "
         "MOMENTO do pagamento (desenho 6-c.1), que a fração anual mal capta.")
    leia("Se a impositividade tirou do governo o controle do ritmo, esses coeficientes deveriam encolher com o tempo.")
    leia("O pagamento também depende da prefeitura (plano de trabalho, impedimento técnico) e da área (saúde paga "
         "fundo a fundo e rápido): são variáveis do 'tudo o mais' que não estão no modelo.")

    titulo("3.3 Quem entra nas moedas discricionárias? y binário: apoiou alguma emenda de relator ou de comissão")
    d9 = d[d["ano"].between(*comum.ANOS_RP9)].copy()
    d9["apoiou_rp9"] = (d9["apoios_rp9"] > 0).astype(int)
    d8 = d[d["ano"].between(2023, 2026)].copy()
    d8["apoiou_rp8"] = (d8["apoios_rp8"] > 0).astype(int)
    m9 = comum.mqo(f"apoiou_rp9 ~ {X} + C(ano)", d9)
    m8 = comum.mqo(f"apoiou_rp8 ~ {X} + C(ano)", d8)
    print(comum.tabela_coef({"RP-9 (2020-22)": m9, "RP-8 (2023-26)": m8}, ["Intercept"] + termos))
    leia("Com y binário (0 ou 1), a regressão de MQO é o 'modelo de probabilidade linear' (cap. 7): cada "
         "coeficiente é a mudança na PROBABILIDADE de o deputado aparecer como apoiador.")
    for nome, m in (("RP-9", m9), ("RP-8", m8)):
        leia(f"{nome}: ser líder muda a probabilidade em {pp(m.params['lider'])}; presidir comissão, "
             f"{pp(m.params['pres_comissao'])}; estar na base, {pp(m.params['na_base'])}; votar 100% com o governo "
             f"em vez de 0%, {pp(m.params['apoio_gov'])}.")
    leia("Hipótese D (líderes): se a moeda discricionária passa pelos caciques, lider e pres_comissao têm de "
         "pesar. Hipótese B (com quem negocia): compare o peso de na_base e de apoio_gov entre RP-9 e RP-8.")

    titulo("3.4 Quanto a política explica? R² de cada modelo")
    for g, m in list(mods.items()) + [("RP-9", m9), ("RP-8", m8)]:
        print(f"{g:12s} R² = {br(m.rsquared)}  n = {int(m.nobs)}")
    leia("O R² inclui as dummies de ano. Um R² baixo quer dizer que base, cargos e voto explicam pouco de quem "
         "recebe mais.")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(disp.index, disp["coef_variacao"], "o-")
    ax.set_xlabel("ano")
    ax.set_ylabel("coeficiente de variação")
    ax.set_title("Desigualdade da fração paga da cota individual entre deputados")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig3_dispersao_emendas.png", dpi=150)
    print("Figura gravada em resultados/fig3_dispersao_emendas.png")


if __name__ == "__main__":
    main()
