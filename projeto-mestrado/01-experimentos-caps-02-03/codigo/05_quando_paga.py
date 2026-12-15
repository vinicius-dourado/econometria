"""Experimento 5 (hipóteses A e C, desenho 6-c.1): se o governo já não escolhe QUANTO pagar, ainda
escolhe QUANDO?

Dado novo: o gold `emendas/fato_parte` traz a data de cada pagamento (ordem bancária, depósito do Fundo
Nacional de Saúde, desembolso do convênio). Com isso dá para ver o calendário do dinheiro de cada
deputado, e não só o total do ano.

Ferramentas: tabelas descritivas, regressão múltipla com dummies de ano por governo (cap. 3) e o viés de
variável omitida com DUAS variáveis omitidas (a fórmula do cap. 3 somada).
Unidade: deputado × exercício (o ano do orçamento a que a emenda pertence).
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import comum
from comum import br, leia, pct, pp, titulo

PRIMEIROS_ANOS = (2015, 2019, 2023)   # estreantes sem emenda (ver experimento 3)
# dia_metade usa um horizonte de 24 meses: 2026 ainda não fechou o ano, por isso fica fora
PERIODOS = {"Temer": (2016, 2018), "Bolsonaro": (2020, 2022), "Lula 3": (2024, 2025)}
ANOS_ELEICAO = {"Temer": [2018], "Bolsonaro": [2020, 2022], "Lula 3": [2024, 2026]}
ROTULO_ELEICAO = {"Temer": "Temer 18", "Bolsonaro": "Bolsonaro 20/22", "Lula 3": "Lula 3 24/26"}
X = "apoio_gov + na_base + lider + pres_comissao"
CAMINHOS = {"fundo_a_fundo": "saúde fundo a fundo", "pix": "transferência especial (Pix)", "outros": "outros caminhos"}


def dias(coef_por_10pp):
    """'4,8 dias antes' / '1,2 dias depois' a partir do coeficiente (dias por 10 p.p. de apoio)."""
    return f"{br(abs(coef_por_10pp), 1)} dias {'antes' if coef_por_10pp < 0 else 'depois'}"


def caminho(dados):
    """frac_pix só entra onde há Pix (2020 em diante); antes, a coluna é toda zero."""
    return " + frac_ff + frac_pix" if dados["frac_pix"].std() > 0 else " + frac_ff"


def no_periodo(r, g):
    a, b = PERIODOS[g]
    return r[r["ano"].between(a, b) & r["governo"].eq(g)]


def calendario_por_ano(d):
    d = d.drop_duplicates(["deputado_id", "ano"])   # 2016 tem duas linhas (Dilma e Temer) por deputado
    t = d.groupby("ano").agg(deputados=("deputado_id", "size"), frac_ate_jun=("frac_ate_jun", "mean"),
                             frac_no_ano=("frac_no_ano", "mean"), dia_metade=("dia_metade", "mean"),
                             dp_dia_metade=("dia_metade", "std"))
    t["eleição"] = np.where(t.index.isin(list(comum.ELEICOES)), "sim", "")
    return t


def janela_eleitoral(p2):
    """Parte do pago no ano civil que caiu nos 3 meses antes do 1º turno (anos pares) ou entre 4/jul e
    3/out (anos ímpares, para comparar)."""
    linhas = []
    for ano in range(2016, 2027):
        fim = pd.Timestamp(comum.ELEICOES.get(ano, f"{ano}-10-04"))
        ini = fim - pd.DateOffset(months=3)
        no_ano = p2[p2["dt"].dt.year == ano]
        dentro = no_ano[(no_ano["dt"] >= ini) & (no_ano["dt"] < fim)]["pago_mi"].sum()
        linhas.append((ano, "sim" if ano in comum.ELEICOES else "", f"{ini:%d/%m}-{fim - pd.Timedelta(days=1):%d/%m}",
                       no_ano["pago_mi"].sum() / 1e3, dentro / no_ano["pago_mi"].sum()))
    return pd.DataFrame(linhas, columns=["ano", "eleição", "janela", "pago_no_ano_bi", "frac_na_janela"]).set_index("ano")


def figura(p2):
    m = p2[p2["dt"] >= comum.INICIO_PAGAMENTOS].copy()
    m["mes"] = m["dt"].dt.to_period("M").dt.to_timestamp()
    s = m.pivot_table(index="mes", columns="caminho", values="pago_mi", aggfunc="sum").fillna(0) / 1e3
    s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="MS"), fill_value=0)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    base = np.zeros(len(s))
    cores = {"fundo_a_fundo": "#4c72b0", "pix": "#dd8452", "outros": "#8c8c8c"}
    for c in ("fundo_a_fundo", "pix", "outros"):
        ax.bar(s.index, s[c], width=25, bottom=base, color=cores[c], label=CAMINHOS[c])
        base += s[c].to_numpy()
    for ano, dia in comum.ELEICOES.items():
        fim = pd.Timestamp(dia)
        ax.axvspan(fim - pd.DateOffset(months=3), fim, color="#999999", alpha=0.18, lw=0)
    ax.axvspan(*comum.SUSPENSAO_STF, color="#c44e52", alpha=0.25, lw=0)
    ax.text(comum.SUSPENSAO_STF[0], base.max() * 0.97, "STF suspende\n(ago-dez/2024)", fontsize=8, color="#c44e52",
            va="top", ha="right")
    ax.text(pd.Timestamp("2016-08-01"), base.max() * 0.97, "faixas cinza: 3 meses\nantes de cada eleição",
            fontsize=8, color="#555555", va="top")
    ax.set_ylabel("R$ bilhões pagos no mês")
    ax.set_title("Emendas individuais (RP-6) dos deputados federais: quanto foi pago em cada mês")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.82), frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig5_calendario_pagamentos.png", dpi=150)
    return s


def main():
    p2 = pd.read_parquet(comum.PAGAMENTOS)
    d = comum.carregar_painel()
    d = d[(d["ano"].between(comum.ANO_EC86, 2026)) & (d["n_votos"] >= comum.MIN_VOTOS_ANO) & (d["autorizado_mi"] > 0)].copy()

    titulo("5.1 O calendário da cota individual, por exercício (média entre os deputados)")
    t = calendario_por_ano(d)
    print(t.round(3).to_string())
    leia("frac_ate_jun = parte da cota autorizada que foi paga até 30 de junho do próprio ano; frac_no_ano = até "
         "31 de dezembro; dia_metade = quantos dias, contados de 1º de janeiro, até o deputado receber metade do que "
         "recebeu em 24 meses; dp_dia_metade = desvio-padrão desse dia entre os deputados.")
    leia(f"Em 2016 só {pct(t.loc[2016, 'frac_no_ano'])} da cota era paga no próprio ano: o resto virava 'restos a "
         f"pagar' para os anos seguintes (em 2015, o 1º ano impositivo, {pct(t.loc[2015, 'frac_no_ano'])}). Em 2023-25 a "
         f"média fica entre {pct(t.loc[2023:2025, 'frac_no_ano'].min())} e {pct(t.loc[2023:2025, 'frac_no_ano'].max())}. "
         "O governo perdeu também boa parte do 'empurrar para depois'.")
    leia(f"Os anos de eleição (pares) pagam no 1º semestre: frac_ate_jun de {pct(t.loc[2022, 'frac_ate_jun'])} em 2022, "
         f"{pct(t.loc[2024, 'frac_ate_jun'])} em 2024 e {pct(t.loc[2026, 'frac_ate_jun'])} em 2026, contra "
         f"{pct(t.loc[2021, 'frac_ate_jun'])} em 2021 e {pct(t.loc[2025, 'frac_ate_jun'])} em 2025.")
    leia(f"O desvio-padrão do dia_metade é a margem de manobra do governo no QUANDO: em 2025, metade da cota chegou "
         f"em média no dia {br(t.loc[2025, 'dia_metade'], 0)}, com desvio de {br(t.loc[2025, 'dp_dia_metade'], 0)} dias "
         "entre deputados. Ainda há diferença de semanas a meses entre quem recebe cedo e quem recebe tarde.")

    titulo("5.2 A vedação eleitoral: parte do pago no ano que caiu nos 3 meses antes do 1º turno")
    j = janela_eleitoral(p2)
    print(j.round(3).to_string())
    leia("A Lei 9.504/1997 (art. 73, VI, a) proíbe transferências voluntárias da União a estados e municípios nos "
         "3 meses antes da eleição, com exceções. Nos anos pares, quase nada é pago nessa janela; nos ímpares, a "
         "mesma época do ano recebe uma fatia normal.")
    s = figura(p2)
    sus = s.loc["2024-07-01":"2025-01-01"].sum(axis=1)
    leia("A suspensão do STF (14/08 a 02/12/2024) aparece nos dados: de agosto a novembro de 2024 os pagamentos "
         f"somam R$ {br(sus.loc['2024-08-01':'2024-11-01'].sum(), 2)} bi, e em dezembro voltam com "
         f"R$ {br(sus.loc['2024-12-01'], 2)} bi. Mas ela coincide com a vedação eleitoral de 2024 (julho a outubro): "
         "só novembro é 'STF puro'. Não é um evento limpo para o pagamento.")
    print("Figura gravada em resultados/fig5_calendario_pagamentos.png")

    titulo("5.3 Quem recebe primeiro? dia_metade = b0 + b1·apoio_gov + b2·na_base + b3·lider + b4·pres_comissao + dummies de ano + u")
    r = d[~d["ano"].isin(PRIMEIROS_ANOS)].dropna(subset=["dia_metade"])
    curto = {g: comum.mqo(f"dia_metade ~ {X} + C(ano)", no_periodo(r, g)) for g in PERIODOS}
    termos = ["apoio_gov", "na_base", "lider", "pres_comissao"]
    print(comum.tabela_coef(curto, termos))
    for g, m in curto.items():
        leia(f"{g}: no mesmo ano, quem vota 10 p.p. mais com o governo recebe metade da cota "
             f"{dias(m.params['apoio_gov'] / 10)}; o líder recebe {dias(m.params['lider'])} que os demais.")
    leia("Coeficiente NEGATIVO de apoio_gov = quem vota com o governo recebe antes. As dummies de ano tiram o "
         "calendário de cada ano (orçamento atrasado, eleição): a comparação é entre deputados no mesmo exercício.")
    leia("Ser líder não adianta o pagamento da cota individual: no Temer e no Bolsonaro o líder recebe até depois, "
         "no Lula 3 só um pouco antes. O que o líder ganha aparece em outra moeda (experimento 3: emendas de comissão).")

    titulo("5.4 Uma variável omitida que o deputado escolhe: o caminho do dinheiro")
    longo = {g: comum.mqo(f"dia_metade ~ {X}{caminho(no_periodo(r, g))} + C(ano)", no_periodo(r, g)) for g in PERIODOS}
    print(comum.tabela_coef(longo, termos + ["frac_ff", "frac_pix"]))
    leia("frac_ff e frac_pix = parte do que o deputado recebeu pela saúde fundo a fundo e por transferência "
         "especial (Pix). Quem escolhe o caminho é o deputado, ao indicar a emenda, e cada caminho tem o seu ritmo.")
    for g in PERIODOS:
        leia(f"{g}: com o caminho no modelo, o coeficiente de apoio_gov vai de {br(curto[g].params['apoio_gov'], 1)} "
             f"para {br(longo[g].params['apoio_gov'], 1)} dias.")
    g = "Lula 3"
    rr = no_periodo(r, g)
    deltas = {v: comum.mqo(f"{v} ~ {X} + C(ano)", rr).params["apoio_gov"] for v in ("frac_ff", "frac_pix")}
    soma = longo[g].params["apoio_gov"] + sum(longo[g].params[v] * deltas[v] for v in deltas)
    leia(f"Conferindo a fórmula do viés com duas omitidas ({g}): b~ = b^ + b^_ff·d_ff + b^_pix·d_pix = "
         f"{br(longo[g].params['apoio_gov'], 2)} + ({br(longo[g].params['frac_ff'], 1)})·({br(deltas['frac_ff'], 4)}) + "
         f"({br(longo[g].params['frac_pix'], 1)})·({br(deltas['frac_pix'], 4)}) = {br(soma, 2)}, igual ao "
         f"{br(curto[g].params['apoio_gov'], 2)} da regressão curta.")
    contrib = {v: longo[g].params[v] * deltas[v] for v in deltas}
    leia(f"Leitura ({g}): quem vota menos com o governo põe mais da cota na saúde fundo a fundo (d_ff = "
         f"{br(deltas['frac_ff'], 3)}) e no Pix (d_pix = {br(deltas['frac_pix'], 3)}), os dois caminhos mais rápidos. "
         f"Sem controlar o caminho, essa rapidez 'premiava' a oposição e escondia {br(sum(contrib.values()), 1)} dias "
         "(por 100 p.p. de apoio) "
         f"da vantagem de quem vota com o governo ({br(contrib['frac_ff'], 1)} pelo fundo a fundo, "
         f"{br(contrib['frac_pix'], 1)} pelo Pix).")

    titulo("5.5 Dentro do mesmo partido (dummies de partido)")
    part = {g: comum.mqo(f"dia_metade ~ {X}{caminho(no_periodo(r, g))} + C(ano) + C(partido)", no_periodo(r, g))
            for g in PERIODOS}
    print(comum.tabela_coef(part, termos))
    for g, m in part.items():
        leia(f"{g}: comparando deputados do MESMO partido, 10 p.p. a mais de apoio = metade da cota "
             f"{dias(m.params['apoio_gov'] / 10)}.")
    leia("Se o coeficiente se mantém dentro do partido, a diferença não é só 'partido da base recebe antes': é o "
         "deputado individual. Se some, o que importa é a sigla (hipótese D: o governo trata com o partido).")

    titulo("5.6 Antes da vedação eleitoral: frac_ate_jun nos anos de eleição")
    el = {}
    for g, anos in ANOS_ELEICAO.items():
        q = d[d["ano"].isin(anos) & d["governo"].eq(g)]
        dummies = " + C(ano)" if len(anos) > 1 else ""
        el[ROTULO_ELEICAO[g]] = comum.mqo(f"frac_ate_jun ~ {X}{caminho(q)}{dummies}", q)
    print(comum.tabela_coef(el, termos + ["frac_ff", "frac_pix"]))
    for g, m in el.items():
        leia(f"{g}: 10 p.p. a mais de apoio ao governo = {pp(m.params['apoio_gov'] / 10, 2)} a mais da cota paga "
             "até 30 de junho, antes da janela em que o dinheiro para.")
    leia("Num ano de eleição, receber antes de julho é o que permite a obra ou o serviço aparecer na campanha "
         "(municipal em 2020 e 2024, do próprio deputado em 2018, 2022 e 2026).")
    leia("Cuidado: o apoio é do mesmo ano do pagamento. O governo pode pagar antes a quem vota com ele, ou o "
         "deputado pode votar com o governo porque recebeu antes. Este desenho não separa as duas direções "
         "(o experimento 6 tenta, com a ordem no tempo).")


if __name__ == "__main__":
    main()
