"""Experimento 6 (hipóteses A e D, desenho 6-c.1 em versão de caps. 2-3): o pagamento chega antes das
votações apertadas? E quem recebe antes vota mais com o governo?

Dado novo: a data de cada pagamento das emendas individuais (gold `emendas/fato_parte`), montada por
deputado e por dia no 00_montar_painel.py (dados/pagamentos_rp6_dia.parquet).

Duas unidades:
- dia (2016-2026): quanto foi pago em cada dia, somando todos os deputados. Pergunta: o governo concentra
  o pagamento na semana antes das votações-chave?
- deputado × votação: quanto o deputado recebeu nos 30 dias antes de cada votação, e se votou como o
  governo orientou. Pergunta: quem recebe antes vota mais com o governo?

Ferramentas: regressão com muitas dummies (dia do mês e ano; votação; deputado) feita pelo atalho de
Frisch-Waugh-Lovell (cap. 3, tirar a média de cada grupo), e um PLACEBO: o pagamento DEPOIS da votação não
pode ter causado o voto; se ele "explica" o voto tanto quanto o pagamento antes, o que aparece é seleção
(o governo paga a quem já vota com ele), não troca.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import comum
from comum import br, leia, pct, pp, titulo

comum.usar_chamber()
from analises.comum import p1  # noqa: E402

LEGS = (55, 56, 57)
GOVERNOS_DIA = {"Temer": ("2016-05-12", "2018-12-31"), "Bolsonaro": ("2019-01-01", "2022-12-31"),
                "Lula 3": ("2023-01-01", "2026-12-31")}
CAMINHOS = {"pix": "Pix", "fundo_a_fundo": "fundo a fundo", "outros": "outros caminhos"}


# ---------------------------------------------------------------- bases
def votos():
    partes = []
    for leg in LEGS:
        v = p1.carregar_cache(leg)
        v = v[v["fonte_orient_gov"].isin(comum.ORIENTACAO_PRINCIPAL) & v["seguiu_gov"].notna()]
        partes.append(v[["idVotacao", "data", "deputado_id", "governo", "partido", "na_base", "seguiu_gov",
                         "margem_quorum"]])
    v = pd.concat(partes, ignore_index=True)
    v["data"] = pd.to_datetime(v["data"])
    v = v[v["data"] >= comum.INICIO_PAGAMENTOS].reset_index(drop=True)
    v["na_base"] = v["na_base"].astype(float)
    v["chave"] = (v["margem_quorum"] < comum.MARGEM_CHAVE).astype(int)
    return v


def somas_na_janela(v, pagos, dias):
    """Para cada linha deputado × votação, soma do pago (R$ mi) nos `dias` antes e nos `dias` depois da data
    da votação (o próprio dia fica fora das duas). Usa a soma acumulada por deputado: soma em (a, b] = S(b) - S(a)."""
    antes = np.zeros(len(v))
    depois = np.zeros(len(v))
    diario = pagos.groupby(["deputado_id", "dt"])["pago_mi"].sum().reset_index()
    acum = {dep: (g["dt"].to_numpy().astype("datetime64[D]"), np.concatenate([[0.0], np.cumsum(g["pago_mi"].to_numpy())]))
            for dep, g in diario.groupby("deputado_id")}
    datas = v["data"].to_numpy().astype("datetime64[D]")
    um, n = np.timedelta64(1, "D"), np.timedelta64(dias, "D")
    for dep, idx in v.groupby("deputado_id").indices.items():
        if dep not in acum:
            continue
        d, c = acum[dep]
        S = lambda x: c[np.searchsorted(d, x, side="right")]  # noqa: E731  (soma até o dia x, inclusive)
        D = datas[idx]
        antes[idx] = S(D - um) - S(D - n - um)
        depois[idx] = S(D + n) - S(D)
    return antes, depois


def serie_diaria(p2, v):
    fim = min(p2["dt"].max(), v["data"].max())
    cal = pd.DataFrame(index=pd.date_range(comum.INICIO_PAGAMENTOS, fim))
    for c in CAMINHOS:
        cal[c] = p2[p2["caminho"].eq(c)].groupby("dt")["pago_mi"].sum().reindex(cal.index).fillna(0.0)
    cal["total"] = cal[list(CAMINHOS)].sum(axis=1)
    k = comum.JANELA_AGREGADA
    for nome, datas in (("chave", v.loc[v["chave"].eq(1), "data"].unique()), ("vot", v["data"].unique())):
        antes = pd.Series(0, index=cal.index)
        depois = pd.Series(0, index=cal.index)
        for d in pd.to_datetime(datas):
            antes[(cal.index >= d - pd.Timedelta(days=k)) & (cal.index < d)] = 1
            depois[(cal.index > d) & (cal.index <= d + pd.Timedelta(days=k))] = 1
        cal[f"antes_{nome}"], cal[f"depois_{nome}"] = antes, depois
    cal["dia_util"] = (cal.index.dayofweek < 5).astype(int)
    cal["ano_mes"] = cal.index.strftime("%Y-%m")
    return cal


def figura(cal, v):
    """Pago por dia em torno das votações-chave do Lula 3, descontada a média do mês (para tirar o calendário)."""
    c = cal.loc[GOVERNOS_DIA["Lula 3"][0]:].copy()
    for col in ("pix", "total"):
        c[col + "_dm"] = c[col] - c.groupby("ano_mes")[col].transform("mean")
    datas = pd.to_datetime(v.loc[v["chave"].eq(1) & v["governo"].eq("Lula 3"), "data"].unique())
    rel = range(-15, 16)
    prof = {col: [np.nanmean([c[col + "_dm"].get(d + pd.Timedelta(days=k), np.nan) for d in datas]) for k in rel]
            for col in ("pix", "total")}
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar([k - 0.2 for k in rel], prof["total"], width=0.4, color="#8c8c8c", label="todos os caminhos")
    ax.bar([k + 0.2 for k in rel], prof["pix"], width=0.4, color="#dd8452", label="só Pix")
    ax.axvline(0, color="black", lw=0.8)
    ax.axhline(0, color="black", lw=0.5)
    ax.set_xlabel("dias em relação à votação-chave (0 = dia da votação)")
    ax.set_ylabel("R$ milhões por dia, acima da média do mês")
    ax.set_title(f"Lula 3: pagamento das emendas individuais em torno de {len(datas)} dias com votação-chave")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig6_pagamento_em_torno_da_votacao.png", dpi=150)
    return prof


def tabela(linhas, colunas):
    """Tabela de coeficientes já calculados: {modelo: {termo: valor}}."""
    nomes = list(linhas)
    out = [f"{'':24s}" + "".join(f"{n:>14s}" for n in nomes)]
    for t in colunas:
        out.append(f"{t:24s}" + "".join(f"{br(linhas[n][t], 4) if t in linhas[n] else '':>14s}" for n in nomes))
    return "\n".join(out)


def mais_menos(x):
    return f"R$ {br(abs(x), 1)} mi {'a mais' if x >= 0 else 'a menos'}"


def efeitos_fixos(d, xs, grupos):
    xs = [x for x in xs if d[x].std() > 0]   # ex.: não havia Pix no governo Temer
    res = comum.tirar_medias(d, ["seguiu_gov"] + xs, grupos)
    return comum.mqo_sem_constante("seguiu_gov", xs, res)


def main():
    p2 = pd.read_parquet(comum.PAGAMENTOS)
    v = votos()

    # ------------------------------------------------------------ série diária
    cal = serie_diaria(p2, v)
    titulo(f"6.1 O pago sobe na semana antes das votações-chave? (série diária, {cal.index.min():%Y}-{cal.index.max():%Y})")
    n_chave = v.loc[v["chave"].eq(1), "data"].nunique()
    print(f"Dias com votação orientada pelo governo: {v['data'].nunique()}; com votação-chave (margem < "
          f"{pct(comum.MARGEM_CHAVE, 0)} do quórum): {n_chave}. Pago médio por dia: R$ {br(cal['total'].mean(), 1)} mi.")
    f = "~ antes_chave + depois_chave + antes_vot + depois_vot + dia_util + C(ano_mes)"
    termos = ["antes_chave", "depois_chave", "antes_vot", "depois_vot"]
    mods = {CAMINHOS.get(c, c): comum.mqo(c + f, cal) for c in ("total", "pix", "fundo_a_fundo", "outros")}
    print(comum.tabela_coef(mods, termos))
    leia(f"y = R$ milhões pagos no dia. antes_chave = 1 nos {comum.JANELA_AGREGADA} dias antes de uma votação-chave; "
         "depois_chave = 1 nos 7 dias depois; antes_vot/depois_vot, o mesmo para qualquer votação orientada. "
         "As dummies de mês (C(ano_mes), uma para cada mês de cada ano) fazem a comparação ser entre dias do "
         "MESMO mês: o calendário (dezembro, eleição, suspensão do STF) sai da conta.")
    m = mods["total"]
    leia(f"Na semana antes de uma votação-chave paga-se {mais_menos(m.params['antes_chave'])} por dia "
         f"(média de R$ {br(cal['total'].mean(), 1)} mi); na semana DEPOIS, {mais_menos(m.params['depois_chave'])}. "
         f"Quase tudo vem do Pix ({mais_menos(mods['Pix'].params['antes_chave'])}); o fundo a fundo da saúde fica em "
         f"{mais_menos(mods['fundo a fundo'].params['antes_chave'])}.")
    por_gov = {}
    for g, (a, b) in GOVERNOS_DIA.items():
        por_gov[g] = comum.mqo("total" + f, cal.loc[a:b])
    print()
    print(comum.tabela_coef(por_gov, termos))
    for g, m in por_gov.items():
        leia(f"{g}: {mais_menos(m.params['antes_chave'])} por dia na semana antes das votações-chave e "
             f"{mais_menos(m.params['depois_chave'])} na semana depois (média do período: "
             f"R$ {br(cal.loc[GOVERNOS_DIA[g][0]:GOVERNOS_DIA[g][1], 'total'].mean(), 1)} mi/dia).")
    leia("Sem erro-padrão ainda (cap. 4), não dá para dizer o que é ruído. Mas 'sobe antes, cai depois' aparece "
         "só no Lula 3, e é o padrão que o desenho 6-c.1 procura (H1: o pagamento se concentra antes das "
         "votações-chave). No Temer e no Bolsonaro o sinal é o contrário.")

    prof = figura(cal, v)
    media = lambda col, ks: np.mean([prof[col][k + 15] for k in ks])  # noqa: E731
    leia(f"Figura 6 (sem as dummies de 6.1, só tirando a média do mês): nos 7 dias antes de uma votação-chave do "
         f"Lula 3, o total pago fica em média {mais_menos(media('total', range(-7, 0)))} por dia que a média do mês "
         f"(o Pix, {mais_menos(media('pix', range(-7, 0)))}); nos 7 dias depois, "
         f"{mais_menos(media('total', range(1, 8)))} (o Pix, {mais_menos(media('pix', range(1, 8)))}). Dia a dia "
         "a série é ruidosa: o pagamento sai em lotes.")
    print("Figura gravada em resultados/fig6_pagamento_em_torno_da_votacao.png")

    # ------------------------------------------------------------ para quem vai
    titulo("6.2 Para quem vai o Pix da semana antes? (Lula 3, por grupo de deputado no ano)")
    pn = comum.carregar_painel().groupby(["deputado_id", "ano"])["apoio_gov"].mean().rename("apoio_ano").reset_index()
    q = p2[(p2["dt"] >= GOVERNOS_DIA["Lula 3"][0]) & p2["caminho"].eq("pix")].copy()
    q["ano"] = q["dt"].dt.year
    q = q.merge(pn, on=["deputado_id", "ano"], how="left")
    q["grupo"] = np.select([q["apoio_ano"] >= 0.8, q["apoio_ano"] < 0.5, q["apoio_ano"].notna()],
                           ["vota com o governo 80%+", "vota com o governo <50%", "entre 50% e 80%"],
                           "não votou no ano (ex.: virou ministro)")
    q["semana_antes"] = np.where(q["dt"].isin(cal.index[cal["antes_chave"].eq(1)]), "semana antes", "demais dias")
    comp = q.pivot_table(index="grupo", columns="semana_antes", values="pago_mi", aggfunc="sum")
    comp = (comp / comp.sum()).reindex(["vota com o governo 80%+", "entre 50% e 80%", "vota com o governo <50%",
                                        "não votou no ano (ex.: virou ministro)"])
    print(comp.round(3).to_string())
    leia("Cada coluna soma 1. Se o governo usasse a semana antes da votação para pagar SÓ os aliados, a coluna "
         "'semana antes' teria mais peso no grupo fiel e menos na oposição.")
    leia(f"Não é o que aparece: a oposição (<50%) recebe {pct(comp.loc['vota com o governo <50%', 'semana antes'])} "
         f"do Pix da semana antes e {pct(comp.loc['vota com o governo <50%', 'demais dias'])} dos demais dias. O "
         "governo acelera para todos. É compatível com negociação coletiva (com o presidente da Câmara e os "
         "líderes, hipótese D), e não com compra de votos um a um.")

    # ------------------------------------------------------------ deputado × votação
    titulo(f"6.3 Deputado × votação: recebeu nos {comum.JANELA_VOTO} dias antes, votou com o governo?")
    v["pago_antes"], v["pago_depois"] = somas_na_janela(v, p2, comum.JANELA_VOTO)
    v["pix_antes"], v["pix_depois"] = somas_na_janela(v, p2[p2["caminho"].eq("pix")], comum.JANELA_VOTO)
    v["outros_antes"] = v["pago_antes"] - v["pix_antes"]
    v["outros_depois"] = v["pago_depois"] - v["pix_depois"]
    print(f"{len(v)} linhas deputado × votação, {v['idVotacao'].nunique()} votações, {v['deputado_id'].nunique()} "
          f"deputados. Receberam algo nos {comum.JANELA_VOTO} dias antes: {pct((v['pago_antes'] > 0).mean())}; média "
          f"R$ {br(v['pago_antes'].mean(), 2)} mi.")
    res = {
        "(1) simples": comum.mqo("seguiu_gov ~ pago_antes", v).params,
        "(2) +base": comum.mqo("seguiu_gov ~ pago_antes + na_base", v).params,
        "(3) +votação": efeitos_fixos(v, ["pago_antes", "na_base"], ["idVotacao"]),
        "(4) +deputado": efeitos_fixos(v, ["pago_antes", "na_base"], ["idVotacao", "deputado_id"]),
        "(5) placebo": efeitos_fixos(v, ["pago_depois", "na_base"], ["idVotacao", "deputado_id"]),
    }
    print(tabela(res, ["pago_antes", "pago_depois", "na_base"]))
    leia("y = 1 se o deputado votou como o governo orientou (modelo de probabilidade linear). Coeficiente de "
         "pago_antes = mudança na probabilidade para cada R$ 1 milhão recebido nos 30 dias antes.")
    leia(f"(1) e (2): cada R$ 1 mi anda junto com {pp(res['(2) +base']['pago_antes'], 2)} na probabilidade. O sinal "
         "negativo vem de QUANDO se paga: o dinheiro se concentra em épocas (dezembro, véspera de eleição) com "
         "votações diferentes. Com as dummies de votação (3), a comparação é entre deputados na MESMA votação: "
         f"{pp(res['(3) +votação']['pago_antes'], 2)}.")
    leia(f"(4) compara também o deputado com ele mesmo em outras votações: {pp(res['(4) +deputado']['pago_antes'], 2)} "
         f"por R$ 1 mi. O placebo (5), com o pago DEPOIS da votação: {pp(res['(5) placebo']['pago_depois'], 2)}. "
         "Os dois são praticamente zero: no nível do deputado, receber nos 30 dias antes não anda junto com votar "
         "mais com o governo.")

    titulo("6.4 Conferindo o atalho: dummies de verdade × tirar as médias (Lula 3, votações-chave)")
    a = v[v["governo"].eq("Lula 3") & v["chave"].eq(1)].reset_index(drop=True)
    cheio = comum.mqo("seguiu_gov ~ pago_antes + na_base + C(idVotacao) + C(deputado_id)", a)
    atalho = efeitos_fixos(a, ["pago_antes", "na_base"], ["idVotacao", "deputado_id"])
    print(f"Com {a['idVotacao'].nunique()} + {a['deputado_id'].nunique()} dummies: pago_antes = "
          f"{br(cheio.params['pago_antes'], 6)}; pelo atalho: {br(atalho['pago_antes'], 6)}")
    leia("Mesmo número (FWL, cap. 3): regredir nas dummies e ficar com o resíduo é o mesmo que tirar a média de "
         "cada grupo. Com 1 milhão de linhas e 4 mil dummies, só o atalho cabe na memória.")

    titulo("6.5 Por governo, só votações-chave, e o Pix separado")
    linhas = {}
    for g, rot in (("Temer", "Temer"), ("Bolsonaro", "Bolson."), ("Lula 3", "Lula 3")):
        for nome, amostra in (("todas", v[v["governo"].eq(g)]), ("chave", v[v["governo"].eq(g) & v["chave"].eq(1)])):
            amostra = amostra.reset_index(drop=True)
            linhas[f"{rot} {nome}"] = efeitos_fixos(amostra, ["pix_antes", "outros_antes", "pix_depois", "outros_depois",
                                                                 "na_base"], ["idVotacao", "deputado_id"])
    print(tabela(linhas, ["pix_antes", "outros_antes", "pix_depois", "outros_depois"]))
    leia("Todas as colunas com dummies de votação e de deputado. Coeficientes por R$ 1 milhão. As linhas "
         "'depois' são o placebo. No Temer não havia Pix (começa em 2020).")
    lc = linhas["Lula 3 chave"]
    leia(f"Lula 3, votações-chave: R$ 1 mi de Pix nos 30 dias antes = {pp(lc['pix_antes'], 2)}; depois (placebo) = "
         f"{pp(lc['pix_depois'], 2)}. O Pix sobe antes das votações apertadas (6.1), mas não separa quem vota com o "
         "governo de quem não vota.")

    titulo("6.6 Os 'indecisos': deputados que no ano anterior votaram com o governo entre 30% e 70% das vezes")
    ant = comum.carregar_painel().groupby(["deputado_id", "ano"])["apoio_gov"].mean().rename("apoio_ano_anterior").reset_index()
    ant["ano"] += 1
    v["ano"] = v["data"].dt.year
    v = v.merge(ant, on=["deputado_id", "ano"], how="left")
    ind = v[v["apoio_ano_anterior"].between(0.3, 0.7)].reset_index(drop=True)
    r_ind = efeitos_fixos(ind, ["pago_antes", "pago_depois", "na_base"], ["idVotacao", "deputado_id"])
    print(f"{len(ind)} linhas, {ind['deputado_id'].nunique()} deputados. pago_antes = {br(r_ind['pago_antes'], 4)}; "
          f"pago_depois (placebo) = {br(r_ind['pago_depois'], 4)}")
    leia("O desenho 6-c.1 espera o efeito concentrado em quem pode mudar de lado. Usar o apoio do ano ANTERIOR "
         "evita que o próprio voto defina o grupo.")
    leia(f"Também aqui: {pp(r_ind['pago_antes'], 2)} por R$ 1 mi antes e {pp(r_ind['pago_depois'], 2)} depois.")

    titulo("6.7 E quando o pagamento parou? Apoio antes, durante e depois da suspensão do STF (2024-25)")
    ini, fim = comum.SUSPENSAO_STF
    j = v[(v["data"] >= "2024-02-01") & (v["data"] <= "2025-07-31")].copy()
    j["fase"] = np.select([j["data"] < ini, j["data"] < fim], ["1 antes (fev-ago/24)", "2 suspenso"], "3 depois (dez/24-jul/25)")
    t = j.groupby("fase").agg(votacoes=("idVotacao", "nunique"), apoio=("seguiu_gov", "mean"),
                              frac_chave=("chave", "mean"), pago_30d_antes=("pago_antes", "mean"))
    print(t.round(3).to_string())
    leia(f"Sem pagamento nenhum, o apoio médio NÃO caiu: {pct(t['apoio'].iloc[1])} durante a suspensão, contra "
         f"{pct(t['apoio'].iloc[0])} antes e {pct(t['apoio'].iloc[2])} depois.")
    leia("Mas 'tudo o mais' não ficou constante: era campanha municipal e a pauta mudou (menos votações-chave na "
         "suspensão). A taxa de apoio depende do que se vota, e o desenho certo para o choque é o de "
         "diferenças em diferenças (cap. 13).")


if __name__ == "__main__":
    main()
