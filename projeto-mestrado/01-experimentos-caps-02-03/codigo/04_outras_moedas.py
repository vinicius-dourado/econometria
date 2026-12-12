"""Experimento 4 (hipótese C): as outras moedas ganharam peso?

Ferramentas: série temporal descritiva e uma regressão simples com poucas observações (cap. 2),
para mostrar o que dá e o que não dá para concluir com n = 20.
Moedas observadas: emendas individuais e de bancada (empenhos do Portal), emendas de comissão
(RP-8, SIGA Brasil) e pastas (índice de proporcionalidade ministérios × cadeiras, Ipea).
"""
import matplotlib.pyplot as plt
import pandas as pd

import comum
from comum import br, leia, titulo


def proporcionalidade_por_ano():
    """Índice do gabinete vigente em 1º de julho de cada ano (prop_v1, 0 a 100)."""
    g = pd.read_parquet(comum.CHAMBER / "dados/gabinetes/proporcionalidade.parquet")
    g["inicio"] = pd.to_datetime(g["inicio"])
    g = g.sort_values("inicio")
    linhas = []
    for ano in range(2007, 2027):
        vig = g[g["inicio"] <= pd.Timestamp(f"{ano}-07-01")].iloc[-1]
        linhas.append((ano, vig["gabinete"], vig["prop_v1"]))
    return pd.DataFrame(linhas, columns=["ano", "gabinete", "prop_v1"]).set_index("ano")


def rp8_por_ano():
    x = pd.read_excel(comum.CHAMBER / "dados/emendas/emendas_rp8_por_autor.xlsx")
    x["ano"] = x["Emenda (Número/Ano)"].astype(str).str[-4:].astype(int)
    return (x.groupby("ano")[["Autorizado", "Empenhado"]].sum() / 1e9).rename(
        columns={"Autorizado": "rp8_autorizado", "Empenhado": "rp8_empenhado"})


def main():
    titulo("4.1 Quanto foi empenhado em cada moeda (R$ bilhões correntes)")
    emp = pd.read_csv(comum.DADOS / "empenhos_por_tipo_ano.csv", index_col="ano")
    t = emp[["individual", "bancada"]].join(rp8_por_ano(), how="left").join(proporcionalidade_por_ano())
    t = t.loc[2015:2026]
    print(t.round(2).to_string())
    leia("individual e bancada: empenhos com detalhe no Portal. Estão INCOMPLETOS (a carga do detalhe não "
         "terminou; ver emendas-parlamentares, docs/MODELO_DIMENSIONAL.md §8.3) e servem para ver a forma da "
         "série, não o total.")
    leia("rp8: emendas de comissão no SIGA Brasil. O arquivo só traz anos de 2020 em diante, e 2020-2022 "
         "quase vazios. O RP-9 (relator, 2020-2022) não está em nenhuma base deste repositório: é a maior "
         "lacuna para a hipótese C.")
    r = t["rp8_autorizado"]
    leia(f"O RP-8 autorizado salta de R$ {br(r.get(2022, float('nan')), 2)} bi em 2022 para "
         f"R$ {br(r.get(2023, float('nan')), 2)} bi em 2023 e R$ {br(r.get(2024, float('nan')), 2)} bi em 2024, logo "
         "depois que o STF derrubou o RP-9. É o padrão que a hipótese C prevê (a negociação migra para a "
         "moeda que continuou discricionária), mas sem o RP-9 medido não dá para dizer quanto do RP-9 virou RP-8.")

    titulo("4.2 Pastas: proporcionalidade do gabinete e apoio médio por ano (2007-2026)")
    d = comum.carregar_painel()
    d = d[d["n_votos"] >= comum.MIN_VOTOS_ANO]
    a = d.groupby("ano")["apoio_gov"].mean().to_frame().join(proporcionalidade_por_ano())
    print(a.round(3).to_string())
    m = comum.mqo("apoio_gov ~ prop_v1", a.reset_index())
    print(comum.tabela_coef({"anual": m}, ["Intercept", "prop_v1"]))
    leia(f"b1 = {br(m.params['prop_v1'], 4)}: 10 pontos a mais no índice de proporcionalidade andam junto com "
         f"{br(10 * m.params['prop_v1'] * 100, 1)} p.p. de apoio médio no ano. R² = {br(m.rsquared)}.")
    leia("Com n = 20 anos, um ou dois anos atípicos (2015, a crise de Dilma; 2019, Bolsonaro sem coalizão) "
         "mudam muito a reta. E os anos não são independentes entre si (série temporal, caps. 10-12). Este "
         "número é um ponto de partida, não um resultado.")

    fig, ax1 = plt.subplots(figsize=(9, 4.5))
    ax1.bar(t.index - 0.2, t["individual"], width=0.4, label="individual (empenhos com detalhe)")
    ax1.bar(t.index + 0.2, t["bancada"], width=0.4, label="bancada (empenhos com detalhe)")
    ax1.plot(t.index, t["rp8_autorizado"], "k^-", label="comissão RP-8 (autorizado, SIGA)")
    ax1.set_ylabel("R$ bilhões correntes")
    ax1.set_xlabel("ano")
    ax2 = ax1.twinx()
    ax2.plot(t.index, t["prop_v1"], "o:", color="tab:green", label="proporcionalidade do gabinete (eixo direito)")
    ax2.set_ylabel("índice 0-100")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, fontsize=7, loc="upper left")
    ax1.set_title("Moedas da coalizão observadas nos dados (RP-9 ausente)")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig4_moedas.png", dpi=150)
    print("Figura gravada em resultados/fig4_moedas.png")


if __name__ == "__main__":
    main()
