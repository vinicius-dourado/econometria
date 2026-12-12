"""Experimento 3 (hipóteses B e D): quem tem mais emendas executadas, e isso mudou entre governos?

Ferramentas: regressão múltipla estimada separadamente em cada período, comparação de
coeficientes e de R² (cap. 3). Aqui a emenda é o y: a pergunta é para quem o dinheiro anda mais
rápido, não o efeito dele sobre o voto.
Unidade: deputado × ano, 2015 a 2026, sem o primeiro ano de cada legislatura.
"""
import matplotlib.pyplot as plt

import comum
from comum import br, leia, pct, titulo

# No primeiro ano da legislatura (2015, 2019, 2023) as emendas pagas são da legislatura anterior: os
# estreantes têm zero por construção, não por escolha do governo. Esses anos ficam de fora.
PRIMEIROS_ANOS = (2015, 2019, 2023)
PERIODOS = {"Dilma 2 / Temer (2016-18)": (2016, 2018), "Bolsonaro (2020-22)": (2020, 2022),
            "Lula 3 (2024-26)": (2024, 2026)}


def main():
    d = comum.carregar_painel()
    d = d[(d["ano"] >= comum.ANO_EC86) & ~d["ano"].isin(PRIMEIROS_ANOS) & (d["n_votos"] >= comum.MIN_VOTOS_ANO)
          & (d["autor_ligado"] == 1)].copy()

    titulo("3.1 A cota fixa iguala os deputados? Dispersão das emendas executadas por ano")
    disp = d[d["emendas_mi"] > 0].groupby("ano")["emendas_mi"].agg(media="mean", dp="std")
    disp["coef_variacao"] = disp["dp"] / disp["media"]
    print(disp.round(3).to_string())
    leia("O coeficiente de variação (desvio-padrão ÷ média) mede a desigualdade entre deputados sem depender "
         "do nível. Se a cota impositiva igualasse a execução, ele deveria ser pequeno e estável.")
    leia(f"Ele vai de {br(disp.loc[2016:2018, 'coef_variacao'].mean(), 2)} (média 2016-18) para "
         f"{br(disp.loc[2020:2022, 'coef_variacao'].mean(), 2)} (2020-22) e "
         f"{br(disp.loc[2024:2026, 'coef_variacao'].mean(), 2)} (2024-26). Parte disso pode ser a carga "
         "incompleta do detalhe dos empenhos, que não é igual entre anos.")

    titulo("3.2 emendas_mi = b0 + b1·na_base + b2·lider + b3·pres_comissao + b4·apoio_gov + u, por período")
    termos = ["Intercept", "na_base", "lider", "pres_comissao", "apoio_gov"]
    mods = {}
    for nome, (ini, fim) in PERIODOS.items():
        x = d[d["ano"].between(ini, fim)]
        mods[nome.split(" (")[0]] = comum.mqo("emendas_mi ~ na_base + lider + pres_comissao + apoio_gov + C(ano)", x)
    print(comum.tabela_coef(mods, termos))
    print("(cada modelo tem também uma dummy por ano, omitida da tabela)")
    for nome, m in mods.items():
        leia(f"{nome}: estar na base o ano todo anda junto com R$ {br(m.params['na_base'], 2)} mi; ser líder, "
             f"R$ {br(m.params['lider'], 2)} mi; votar 100% com o governo em vez de 0%, R$ {br(m.params['apoio_gov'], 2)} mi.")
    leia("Ler a coluna como 'para quem o governo executa mais'. Se a impositividade tirou do governo o "
         "controle da execução, esses coeficientes deveriam ser próximos de zero. Se o governo passou a "
         "negociar com outros (hipótese B) ou com os líderes (hipótese D), o padrão muda entre colunas.")
    leia("Cuidado: o pagamento também depende da prefeitura (plano de trabalho, impedimento técnico) e da "
         "área (saúde paga fundo a fundo e rápido). Essas variáveis estão no 'tudo o mais'.")

    titulo("3.3 Quanto a política explica? R² de cada período")
    for nome, m in mods.items():
        print(f"{nome:16s} R² = {br(m.rsquared)}  n = {int(m.nobs)}")
    leia("O R² inclui as dummies de ano, que só tiram diferenças de nível entre anos. Um R² baixo quer dizer "
         "que base, liderança e voto explicam pouco da diferença de execução entre deputados.")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(disp.index, disp["coef_variacao"], "o-")
    ax.set_xlabel("ano")
    ax.set_ylabel("coeficiente de variação")
    ax.set_title("Desigualdade das emendas individuais empenhadas entre deputados")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig3_dispersao_emendas.png", dpi=150)
    print("Figura gravada em resultados/fig3_dispersao_emendas.png")


if __name__ == "__main__":
    main()
