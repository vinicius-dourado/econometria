"""Experimento 4 (hipótese C): as outras moedas ganharam peso?

Ferramentas: série temporal descritiva e regressões simples com poucas observações (cap. 2), para
mostrar o que dá e o que não dá para concluir com n = 12 ou n = 20.
Moedas observadas: emendas individuais (RP-6), de bancada (RP-7), de comissão (RP-8) e de relator
(RP-9), pelo SIGA Brasil (gold `emendas/dim_emenda`), e pastas (índice de proporcionalidade
ministérios × cadeiras, Ipea, no chamberofdeputiesBrazil).
"""
import matplotlib.pyplot as plt
import pandas as pd

import comum
from comum import br, leia, pct, pp, titulo

NOMES_RP = {6: "individual (RP-6)", 7: "bancada (RP-7)", 8: "comissão (RP-8)", 9: "relator (RP-9)"}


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


def main():
    titulo("4.1 Empenhado por tipo de emenda (R$ bilhões correntes, SIGA Brasil)")
    s = pd.read_csv(comum.DADOS / "siga_por_rp_ano.csv")
    emp = s.pivot(index="ano", columns="rp", values="valor_empenhado").fillna(0.0)
    emp.columns = [NOMES_RP[c] for c in emp.columns]
    emp["total"] = emp.sum(axis=1)
    emp["discricionárias (RP-8 + RP-9)"] = emp[NOMES_RP[8]] + emp[NOMES_RP[9]]
    emp["% discricionárias"] = emp["discricionárias (RP-8 + RP-9)"] / emp["total"]
    t = emp.join(proporcionalidade_por_ano())
    print(t.round(2).to_string())
    leia("Valores nominais, sem descontar a inflação; servem para ver a composição em cada ano.")
    leia(f"O RP-9 aparece de 2020 a 2022: R$ {br(t.loc[2020, NOMES_RP[9]], 1)} bi em 2020, mais do que o dobro "
         f"das individuais ({br(t.loc[2020, NOMES_RP[6]], 1)} bi). As discricionárias foram "
         f"{pct(t.loc[2020, '% discricionárias'])} do empenhado em emendas em 2020.")
    leia(f"Com o fim do RP-9 (STF, dez./2022), o RP-8 sobe de R$ {br(t.loc[2022, NOMES_RP[8]], 2)} bi (2022) para "
         f"R$ {br(t.loc[2023, NOMES_RP[8]], 1)} bi (2023) e R$ {br(t.loc[2024, NOMES_RP[8]], 1)} bi (2024). A fatia "
         f"discricionária cai para {pct(t.loc[2023, '% discricionárias'])} em 2023 e fica perto de "
         f"{pct(t.loc[2024:2026, '% discricionárias'].mean())} depois: a moeda migrou, mas não por inteiro, porque "
         "a EC 126/2022 mandou metade do antigo RP-9 para as individuais.")
    leia(f"As individuais dobram em 2023 (R$ {br(t.loc[2022, NOMES_RP[6]], 1)} → {br(t.loc[2023, NOMES_RP[6]], 1)} bi). "
         "Mais dinheiro passou para a moeda impositiva, que o governo não controla.")
    leia("Os anos Bolsonaro juntam proporcionalidade das pastas perto de zero e a maior fatia discricionária da "
         "série. É o padrão da hipótese C: sem pastas para os partidos, a coalizão foi paga com outra moeda.")

    titulo("4.2 Regressões anuais: apoio médio contra pastas (2007-2026) e contra a fatia discricionária (2015-2026)")
    d = comum.carregar_painel()
    d = d[d["n_votos"] >= comum.MIN_VOTOS_ANO]
    a = d.groupby("ano")["apoio_gov"].mean().to_frame().join(proporcionalidade_por_ano())
    a = a.join(emp[["% discricionárias"]].rename(columns={"% discricionárias": "frac_discr"}))
    m1 = comum.mqo("apoio_gov ~ prop_v1", a.reset_index())
    m2 = comum.mqo("apoio_gov ~ frac_discr", a.dropna(subset=["frac_discr"]).reset_index())
    m3 = comum.mqo("apoio_gov ~ prop_v1 + frac_discr", a.dropna(subset=["frac_discr"]).reset_index())
    print(comum.tabela_coef({"pastas": m1, "discricionárias": m2, "as duas": m3}, ["Intercept", "prop_v1", "frac_discr"]))
    leia(f"Pastas: 10 pontos a mais no índice andam junto com {pp(10 * m1.params['prop_v1'])} de apoio médio no ano "
         f"(R² = {br(m1.rsquared)}, n = 20).")
    leia(f"Discricionárias: 10 pontos percentuais a mais de RP-8 + RP-9 no total de emendas andam junto com "
         f"{pp(0.10 * m2.params['frac_discr'])} de apoio (R² = {br(m2.rsquared)}, n = 12).")
    leia(f"Juntas (n = 12): pastas {br(m3.params['prop_v1'], 4)}, discricionárias {br(m3.params['frac_discr'], 3)}. "
         "Com tão poucos anos, um ano atípico (2015, a crise de Dilma) move a reta, e os anos não são "
         "independentes entre si (série temporal, caps. 10 a 12). São pontos de partida, não resultados.")

    fig, ax1 = plt.subplots(figsize=(9, 4.5))
    base = pd.Series(0.0, index=emp.index)
    for c in [NOMES_RP[6], NOMES_RP[7], NOMES_RP[8], NOMES_RP[9]]:
        ax1.bar(emp.index, emp[c], bottom=base, label=c)
        base = base + emp[c]
    ax1.set_ylim(0, base.max() * 1.35)
    ax1.set_ylabel("R$ bilhões correntes (empenhado)")
    ax1.set_xlabel("ano")
    ax2 = ax1.twinx()
    ax2.plot(t.index, t["prop_v1"], "ko:", label="proporcionalidade das pastas (eixo direito)")
    ax2.set_ylabel("índice 0-100")
    ax2.set_ylim(0, 100)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, fontsize=7, loc="upper left", ncol=2)
    ax1.set_title("Moedas da coalizão: emendas por tipo (SIGA) e pastas (Ipea)")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig4_moedas.png", dpi=150)
    print("Figura gravada em resultados/fig4_moedas.png")


if __name__ == "__main__":
    main()
