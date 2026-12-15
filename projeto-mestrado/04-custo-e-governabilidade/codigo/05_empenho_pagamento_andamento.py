"""Passo 5: emendas pelo EMPENHO, pelo PAGAMENTO e pelo ANDAMENTO, no tempo das votações.

O passo 2 mede as emendas pelo valor PAGO no mês. Duas objeções (Vinicius, 15/12/2026):
1. a negociação aparece antes do pagamento: o governo pode EMPENHAR (reservar o dinheiro para aquela emenda)
   antes da votação e pagar depois. Empenho e pagamento são sinais diferentes; qualquer um dos dois mostra
   que a emenda andou, e andamento já é sinal de que o governo quer negociar;
2. o efeito pode cair em outro mês: empenhar antes da votação (compra) ou pagar depois dela (prêmio).

Continuamos no custo NACIONAL (o total do país, igual para todos os deputados). Três medidas das emendas
individuais (RP-6), deputados e senadores, a partir do gold do emendas-parlamentares (`emendas/fato_parte`):
- empenho: valor reservado (nota de empenho) na data do empenho (`dt_reserva`);
- pagamento: valor pago na data do 1º pagamento (ou do depósito do FNS, na saúde fundo a fundo);
- andamento: valor das emendas que tiveram empenho OU pagamento no período. Uma parte empenhada e paga no
  mesmo período conta uma vez só (pelo maior dos dois valores).
Período: 2016-2026. Em 2014-2015 o gold só tem parte das notas de empenho (R$ 2,5 e 3,4 bi, contra R$ 7 bi
ou mais de 2016 em diante). A liquidação não tem data no gold.

Dois testes:
A. painel deputado × mês (o mesmo do passo 2), com as três medidas, sozinhas e juntas;
B. deputado × votação: o apoio na votação contra o que andou no país nos 30 dias ANTES da votação (compra) e
   nos 30 dias DEPOIS (prêmio). Assim o tempo é o da votação, não o do calendário.

Saídas: dados/fluxo_rp6_dia.parquet, resultados/tab5_empenho_pagamento.md, resultados/fig4_fluxo_mensal.png
"""
import importlib.util

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import comum
from comum import br, coef, feols, leia, titulo

INICIO = pd.Timestamp("2016-01-01")
JANELA = 30            # dias antes e depois de cada votação
MEDIDAS = {"empenho": "empenho", "pago": "pagamento", "andamento": "andamento (empenho ou pagamento)"}
FLUXO = comum.DADOS / "partes_rp6.parquet"


# ------------------------------------------------------------------ dados
def partes_rp6():
    """Uma linha por parte de emenda RP-6 com data e valor do empenho e do 1º pagamento."""
    if FLUXO.exists():
        return pd.read_parquet(FLUXO)
    # helper do gold da pasta 01 (credencial em GCS_SA_KEY_JSON; cache em 01-experimentos-caps-02-03/dados/gold)
    caminho = comum.PASTA.parent / "01-experimentos-caps-02-03" / "codigo" / "comum.py"
    spec = importlib.util.spec_from_file_location("comum01", caminho)
    comum01 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(comum01)
    f = comum01.gold("emendas/fato_parte")
    f = f[f["rp"].eq(6)].copy()
    out = pd.DataFrame({
        "dt_emp": pd.to_datetime(f["dt_reserva"], errors="coerce"),
        "v_emp": f["valor_reservado"].fillna(0.0),
        "dt_pag": pd.to_datetime(f["dt_primeiro_pagamento"].fillna(f["dt_deposito"]), errors="coerce"),
        "v_pag": f["valor_pago"].fillna(0.0),
    })
    out.loc[out.v_emp <= 0, "dt_emp"] = pd.NaT
    out.loc[out.v_pag <= 0, "dt_pag"] = pd.NaT
    out = out[out.dt_emp.notna() | out.dt_pag.notna()].reset_index(drop=True)
    out.to_parquet(FLUXO, index=False)
    return out


def fluxo(p, ini, fim):
    """Empenho, pagamento e andamento (R$ milhões) no intervalo [ini, fim)."""
    e = (p.dt_emp >= ini) & (p.dt_emp < fim)
    g = (p.dt_pag >= ini) & (p.dt_pag < fim)
    emp = np.where(e, p.v_emp, 0.0)
    pag = np.where(g, p.v_pag, 0.0)
    return emp.sum() / 1e6, pag.sum() / 1e6, np.maximum(emp, pag).sum() / 1e6


p = partes_rp6()
titulo("0. AS TRÊS MEDIDAS, POR ANO (RP-6, R$ bilhões correntes, pela data do evento)")
anos = []
for a in range(2014, 2027):
    e, g, n = fluxo(p, pd.Timestamp(f"{a}-01-01"), pd.Timestamp(f"{a + 1}-01-01"))
    anos.append((a, e / 1e3, g / 1e3, n / 1e3))
    print(f"  {a}: empenho {br(e / 1e3, 1):>5s}  pagamento {br(g / 1e3, 1):>5s}  andamento {br(n / 1e3, 1):>5s}")
leia("Andamento é maior que cada um e menor que a soma: no mesmo ano, boa parte do que foi empenhado também foi "
     "paga. 2014-2015 ficam fora da análise (empenhos incompletos no gold).")

meses = pd.date_range(INICIO, "2026-11-01", freq="MS")
m = pd.DataFrame([(mm, *fluxo(p, mm, mm + pd.offsets.MonthBegin(1))) for mm in meses],
                 columns=["mes", "empenho", "pago", "andamento"])
for k in MEDIDAS:
    m["log_" + k] = np.log(m[k].clip(lower=1.0))     # piso de R$ 1 milhão para meses quase vazios
    m["log_" + k + "_z"] = comum.z(m["log_" + k])
print(f"\nCorrelação entre os logs mensais: empenho × pagamento {br(m.log_empenho.corr(m.log_pago))}; "
      f"empenho × andamento {br(m.log_empenho.corr(m.log_andamento))}; "
      f"pagamento × andamento {br(m.log_pago.corr(m.log_andamento))}")
leia("Empenho e pagamento andam em meses diferentes (o empenho vem uns 4 meses antes, na mediana), por isso a "
     "correlação mensal entre os dois fica longe de 1. Por isso vale testar os dois, e o andamento junta os dois sinais.")

# ------------------------------------------------------------------ A. painel mensal
titulo("A. PAINEL DEPUTADO × MÊS DA BASE, 2016-2026 (em DP do log; EF deputado × governo, mês do ano, ano eleitoral)")
b = comum.base_analise(so_base=True)
b = b[b.mes >= INICIO].merge(m[["mes"] + [f"log_{k}_z" for k in MEDIDAS]], on="mes", how="left")
F = "apoio ~ {x} + ano_eleicao | deputado_id^governo + mes_do_ano"
linhas = []
print(f"  {br(len(b), 0)} deputado-meses, {b.mes.nunique()} meses.")
for k, nome in MEDIDAS.items():
    r = coef(feols(F.format(x=f"log_{k}_z"), b), f"log_{k}_z")
    print(comum.linha_coef(nome, *r[:3]))
    linhas.append(("A. mês", nome, "mesmo mês", *r))
mj = feols(F.format(x="log_empenho_z + log_pago_z"), b)
for k in ("empenho", "pago"):
    r = coef(mj, f"log_{k}_z")
    print(comum.linha_coef(f"{MEDIDAS[k]} (juntos)", *r[:3]))
    linhas.append(("A. mês", MEDIDAS[k] + ", juntos", "mesmo mês", *r))
leia("Lendo: 1 DP a mais no log do que o país empenhou (ou pagou, ou movimentou) no mês, e o mesmo deputado da base "
     "vota com o governo tantos p.p. a mais ou a menos, no mesmo governo.")

# ------------------------------------------------------------------ B. janelas em torno de cada votação
titulo(f"B. DEPUTADO × VOTAÇÃO: O QUE ANDOU NO PAÍS {JANELA} DIAS ANTES E {JANELA} DIAS DEPOIS DE CADA VOTAÇÃO")
comum.usar_chamber()
from analises.comum import p1  # noqa: E402

v = pd.concat([p1.carregar_cache(leg) for leg in (55, 56, 57)], ignore_index=True)
v = v[v.fonte_orient_gov.isin(comum.ORIENTACAO_PRINCIPAL) & v.seguiu_gov.notna() & v.na_base].copy()
v["data"] = pd.to_datetime(v["data"])
v = v[v.data >= INICIO]
v["apoio"] = v["seguiu_gov"].astype(float) * 100
datas = np.sort(v.data.unique())
jan = pd.Timedelta(days=JANELA)
w = []
for d in pd.to_datetime(datas):
    antes = fluxo(p, d - jan, d)
    depois = fluxo(p, d + pd.Timedelta(days=1), d + pd.Timedelta(days=1) + jan)
    w.append((d, *antes, *depois))
cols = [f"{k}_{q}" for q in ("antes", "depois") for k in MEDIDAS]
w = pd.DataFrame(w, columns=["data"] + cols)
for c in cols:
    w[c + "_z"] = comum.z(np.log(w[c].clip(lower=1.0)))
v = v.merge(w, on="data", how="left")
v["mes"] = v.data.dt.to_period("M").dt.to_timestamp()
v["mes_do_ano"] = v.data.dt.month
v["ano"] = v.data.dt.year
v["ano_eleicao"] = v["ano"].isin(comum.ANOS_ELEICAO).astype(int)
print(f"  {br(len(v), 0)} votos de deputados da base em {br(v.idVotacao.nunique(), 0)} votações "
      f"({len(datas)} dias com votação), {v.data.min():%m/%Y} a {v.data.max():%m/%Y}.")
FV = "apoio ~ {x} | deputado_id^governo + mes_do_ano + ano"
res_v = {}
for k, nome in MEDIDAS.items():
    mm = feols(FV.format(x=f"{k}_antes_z + {k}_depois_z"), v)
    for q, rot in (("antes", f"{JANELA} dias ANTES (compra)"), ("depois", f"{JANELA} dias DEPOIS (prêmio)")):
        r = coef(mm, f"{k}_{q}_z")
        res_v[(k, q)] = r
        print(comum.linha_coef(f"{nome}: {rot}", *r[:3]))
        linhas.append(("B. votação", nome, rot, *r))
leia("Cada coeficiente: p.p. de chance de o deputado da base votar com o governo para 1 DP a mais no log do que "
     "andou no país na janela, com a outra janela fixa. Efeito fixo de ano (a cota anual muda muito, 2023 dobrou) "
     "e de mês do ano (o empenho se concentra em maio-junho e dezembro): sobra o empenho/pagamento a mais ou a "
     "menos que o normal para aquela época daquele ano. EP agrupados por deputado e por mês.")

MARGEM_APERTADA = 0.10   # votação apertada: margem < 10% em relação ao quórum exigido (como na pasta 01)
va = v[v["margem_quorum"] < MARGEM_APERTADA]
print(f"\n  Só votações apertadas ({br(va.idVotacao.nunique(), 0)} votações, {br(len(va), 0)} votos da base):")
print(f"  ({va.mes.nunique()} meses com votação apertada: é o número efetivo de agrupamentos)")
res_a = {}
for k, nome in MEDIDAS.items():
    mm = feols(FV.format(x=f"{k}_antes_z + {k}_depois_z"), va)
    for q, rot in (("antes", f"{JANELA} dias ANTES (compra)"), ("depois", f"{JANELA} dias DEPOIS (prêmio)")):
        r = coef(mm, f"{k}_{q}_z")
        res_a[(k, q)] = r
        print(comum.linha_coef(f"{nome}, apertadas: {rot}", *r[:3]))
        linhas.append(("B. votação apertada", nome, rot, *r))
print("  Tirando um governo de cada vez (andamento, 30 dias DEPOIS):")
for g in comum.MANDATOS:
    if g in set(va.governo):
        r = coef(feols(FV.format(x="andamento_antes_z + andamento_depois_z"), va[va.governo != g]), "andamento_depois_z")
        print(comum.linha_coef(f"   sem {g}", *r[:3]))
leia("Nas votações apertadas, onde cada voto conta e a negociação deveria aparecer mais, o 'antes' continua "
     f"nulo (andamento {br(res_a[('andamento', 'antes')][0], 1)} p.p.). O 'depois' sai NEGATIVO "
     f"({br(res_a[('andamento', 'depois')][0], 1)} p.p., p = {br(res_a[('andamento', 'depois')][2], 3)}): nos dias "
     "seguintes a votações apertadas em que a base foi MENOS fiel, o país movimentou MAIS emendas que o normal. "
     "Isso é o contrário de prêmio a quem apoiou; combina com o governo reagindo a uma votação difícil, para a "
     "próxima (o 'sintoma' do passo 4). Não depende de um governo só: tirando qualquer um, fica entre -4 e -7 p.p. "
     "Cuidados: são 120 votações em 58 meses; votações apertadas vêm em sequência, então a janela 'depois' de uma é "
     "a 'antes' da seguinte; e este é um de muitos testes.")

# ------------------------------------------------------------------ saídas
t = pd.DataFrame(linhas, columns=["teste", "medida", "período", "coef", "EP", "p", "n"])
t["IC 95%"] = [f"{br(c - 1.96 * e, 1)} a {br(c + 1.96 * e, 1)}" for c, e in zip(t.coef, t.EP)]
for c_ in ("coef", "EP"):
    t[c_] = t[c_].map(lambda x: br(x, 2))
t["p"] = t["p"].map(lambda x: br(x, 3))
t = t[["teste", "medida", "período", "coef", "EP", "IC 95%", "p", "n"]].set_index("teste")
ta = pd.DataFrame(anos, columns=["ano", "empenho", "pagamento", "andamento"]).set_index("ano")
for c_ in ta.columns:
    ta[c_] = ta[c_].map(lambda x: br(x, 1))
(comum.RESULTADOS / "tab5_empenho_pagamento.md").write_text(
    "# Emendas individuais pelo empenho, pelo pagamento e pelo andamento (custo nacional)\n\n"
    "RP-6 de deputados e senadores, gold do emendas-parlamentares, pela data de cada evento. Andamento = valor das "
    "partes com empenho OU pagamento no período (uma vez só se houve os dois).\n\n## Por ano (R$ bilhões correntes)\n\n"
    + comum.tabela_md(ta) + "\n\n## Apoio da base\n\nCoeficientes em p.p. de apoio por 1 DP do log da medida. A: deputado × "
    "mês, EF deputado × governo, mês do ano, ano eleitoral. B: deputado × votação, janelas de 30 dias antes e "
    "depois, EF deputado × governo, ano, mês do ano. EP agrupados por deputado e por mês.\n\n" + comum.tabela_md(t) + "\n")

fig, ax = plt.subplots(figsize=(11, 4))
for k, cor in (("empenho", "#1f4e79"), ("pago", "#c55a11")):
    ax.plot(m.mes, m[k] / 1e3, color=cor, lw=1.6, label=MEDIDAS[k])
ax.plot(m.mes, m["andamento"] / 1e3, color="#548235", lw=1.0, ls="--", label=MEDIDAS["andamento"])
ax.set_ylabel("R$ bilhões no mês (correntes)")
ax.set_title("Emendas individuais (RP-6): empenho, pagamento e andamento por mês, 2016-2026", fontsize=10)
ax.legend(frameon=False, fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(comum.RESULTADOS / "fig4_fluxo_mensal.png", dpi=150)
print("\nTabela: resultados/tab5_empenho_pagamento.md; figura: resultados/fig4_fluxo_mensal.png")
