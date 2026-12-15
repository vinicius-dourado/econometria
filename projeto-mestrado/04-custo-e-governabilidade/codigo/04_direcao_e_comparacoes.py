"""Passo 4: quem vem antes, e a comparação com a oposição.

Três perguntas que o passo 2 não responde:
1. Tempo: o apoio responde ao custo do mês ANTERIOR (o dinheiro leva tempo para chegar)? E o custo dos meses
   SEGUINTES "explica" o apoio de hoje? Se o futuro explicar, desconfie: é sinal de causalidade ao contrário
   (o governo reage ao apoio) ou de algo que move os dois. É o teste de "placebo no futuro".
2. Direção: o custo sobe DEPOIS de meses de apoio fraco? (série agregada, dentro do governo)
3. Agenda: o apoio de um mês depende de QUAIS votações o governo levou ao Plenário. Comparar a base com a
   oposição no mesmo mês (efeito fixo de mês) tira tudo o que é comum aos dois, inclusive a agenda. A pergunta
   vira: no mês mais caro, a DISTÂNCIA entre base e oposição aumenta?

Saídas: resultados/fig3_antes_e_depois.png, resultados/tab4_direcao.md
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import comum
from comum import br, coef, feols, leia, titulo

c = comum.carregar_custo().sort_values("mes").reset_index(drop=True)
DEFASAGENS = [-6, -3, -2, -1, 0, 1, 2, 3, 6]   # negativo = custo do FUTURO; positivo = custo do passado
for h in DEFASAGENS:
    for x in ("icg_ajustado", "icg_coalizao"):
        c[f"{x}_h{h:+d}".replace("+", "p").replace("-", "m")] = c[x].shift(h)
nome_h = {h: f"h{h:+d}".replace("+", "p").replace("-", "m") for h in DEFASAGENS}

d = comum.carregar_painel()
d = d[d.n_votos >= comum.MIN_VOTOS_MES].merge(c, on="mes", how="left")
b = d[d.base == 1].copy()
b["t"] = (b.mes.dt.year - 2007) * 12 + b.mes.dt.month
F = "apoio ~ {x} + ano_eleicao | deputado_id^governo + mes_do_ano"
FT = "apoio ~ {x} + ano_eleicao + i(governo, t) | deputado_id^governo + mes_do_ano"   # + tendência por governo
linhas = []

# ------------------------------------------------------------------ 1. defasagens e "placebo no futuro"
titulo("1. APOIO DE HOJE SOBRE O CUSTO DE OUTROS MESES (ICG ajustado, em DP; EF deputado × governo)")
res, rest = {}, {}


def meses(n):
    return "1 mês" if n == 1 else f"{n} meses"


for h in DEFASAGENS:
    x = f"icg_ajustado_{nome_h[h]}"
    res[h] = r = coef(feols(F.format(x=x), b), x)
    rest[h] = rt = coef(feols(FT.format(x=x), b), x)
    rot = "custo do mesmo mês" if h == 0 else (f"custo de {meses(h)} ANTES" if h > 0 else
                                                f"custo de {meses(-h)} DEPOIS (placebo)")
    print(comum.linha_coef(rot, *r[:3]))
    print(comum.linha_coef("   + tendência por governo", *rt[:3]))
    linhas.append(("ICG ajustado", rot, *r))
    linhas.append(("ICG ajustado", rot + ", com tendência por governo", *rt))
leia(f"O custo do mês anterior vem com {br(res[1][0], 1)} p.p. (p = {br(res[1][2], 2)}) e o de 3 meses antes com "
     f"{br(res[3][0], 1)} p.p.: negativos, não positivos. Pagar mais antes não veio com mais apoio depois.")
leia(f"Mas o placebo de 6 meses DEPOIS também sai negativo ({br(res[-6][0], 1)} p.p., p = {br(res[-6][2], 2)}): o "
     "custo de daqui a 6 meses não pode causar o voto de hoje. O que liga os dois é o calendário: dentro de cada "
     "governo o custo tende a subir e o apoio a cair ao longo do mandato. Com a tendência de cada governo, o mês "
     f"anterior cai para {br(rest[1][0], 1)} p.p. (p = {br(rest[1][2], 2)}) e o placebo de 6 meses para "
     f"{br(rest[-6][0], 1)} (p = {br(rest[-6][2], 2)}).")
sig = [h for h in DEFASAGENS if rest[h][2] < 0.05]
leia(f"Com tendência, {len(sig)} de {len(DEFASAGENS)} coeficientes fica(m) abaixo de 5%"
     + (f" (defasagem {', '.join(f'{h:+d}' for h in sig)}: {', '.join(br(rest[h][0], 1) + ' p.p.' for h in sig)})"
        if sig else "") + ". Um coeficiente positivo para o custo do mês SEGUINTE (defasagem -1) se leria como 'o governo paga depois de um mês de "
     "boa votação' (recompensa, não compra). Mas são 18 testes: um ou dois abaixo de 5% aparecem por acaso. É "
     "uma pista para testar com dados de pagamento por deputado (pasta 01), não um achado.")
leia("Nenhuma defasagem mostra o padrão que a hipótese 'custo compra governabilidade' prevê (coeficiente "
     "positivo no mesmo mês ou depois, e zero nos placebos).")

# ------------------------------------------------------------------ 2. direção: apoio fraco → custo depois?
titulo("2. O CUSTO REAGE AO APOIO? (série mensal da base, dentro do governo, EP de Newey-West)")
s = (b.groupby("mes").agg(apoio=("apoio", "mean"), n=("apoio", "size")).reset_index()
     .merge(c[["mes", "mandato", "icg_ajustado", "icg_coalizao"]], on="mes", how="right").sort_values("mes"))
s.loc[s.n < 20, "apoio"] = np.nan
# apoio médio dos 3 meses anteriores (ignora meses sem votação)
s["apoio_3m_antes"] = s["apoio"].shift(1).rolling(3, min_periods=2).mean()
s["mesmo_gov"] = s["mandato"].eq(s["mandato"].shift(3))
s["apoio_10"] = s["apoio_3m_antes"] / 10     # para ler o coeficiente por 10 p.p. de apoio
for x, nome in (("icg_ajustado", "ICG ajustado"), ("icg_coalizao", "ICG de coalizão")):
    s["d_icg"] = s[x].shift(-3) - s[x]        # quanto o índice muda nos 3 meses seguintes
    m = smf.ols("d_icg ~ apoio_10 + C(mandato)", data=s[s.mesmo_gov]).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    r = (m.params["apoio_10"], m.bse["apoio_10"], m.pvalues["apoio_10"], int(m.nobs))
    print(comum.linha_coef(f"Δ{nome} (3 meses seguintes)", *r[:3]))
    linhas.append((nome, "variação do índice nos 3 meses seguintes, por 10 p.p. de apoio nos 3 anteriores", *r))
leia("Como ler: coeficiente negativo = depois de meses em que a base votou MENOS com o governo, o índice SOBE "
     "(em DP do índice, por 10 p.p. a menos de apoio). É o que a leitura 'custo é sintoma' prevê. Os dois saem "
     "negativos, mas com p entre 0,1 e 0,2: indício fraco. A série é curta (~150 meses úteis) e a conta é descritiva: serve para "
     "pôr a dúvida sobre a direção, não para resolvê-la.")

# ------------------------------------------------------------------ 3. base × oposição no mesmo mês
titulo("3. BASE × OPOSIÇÃO NO MESMO MÊS (efeito fixo de mês: tira a agenda)")
print(f"  Amostra: {br(len(d), 0)} deputado-meses, base e fora da base.")
for x, nome in (("icg_ajustado", "ICG ajustado"), ("icg_coalizao", "ICG de coalizão")):
    d["base_x"] = d["base"] * d[x]
    r1 = coef(feols("apoio ~ base_x + base | deputado_id + mes", d), "base_x")
    r2 = coef(feols("apoio ~ base_x | deputado_id + mes + base^governo", d), "base_x")
    print(comum.linha_coef(f"{nome} × base", *r1[:3]))
    print(comum.linha_coef("   + distância base-oposição própria de cada governo", *r2[:3]))
    linhas.append((nome, "distância base − oposição (EF de mês)", *r1))
    linhas.append((nome, "idem, com distância média própria de cada governo", *r2))
leia("Na primeira linha, meses mais caros vêm com a base MAIS distante da oposição. Mas isso é de novo a "
     "comparação entre governos: Lula 2, caro, tem a maior distância entre base e oposição (33 p.p., passo 0) e "
     "Bolsonaro, o mais barato, a menor (19 p.p.). Quando cada governo "
     "tem a sua distância média (segunda linha), sobra só a variação de mês a mês dentro do governo, e ela não "
     "tem sinal claro.")

# tabela e figura
t = pd.DataFrame(linhas, columns=["índice", "comparação", "coef", "EP", "p", "n"])
t["coef"] = t["coef"].map(lambda v: br(v, 2))
t["EP"] = t["EP"].map(lambda v: br(v, 2))
t["p"] = t["p"].map(lambda v: br(v, 3))
(comum.RESULTADOS / "tab4_direcao.md").write_text(
    "# Defasagens, direção e comparação com a oposição\n\n"
    "Painel: apoio da base (p.p.) por 1 DP do índice; EF deputado × governo, mês do ano, ano de eleição; EP "
    "agrupados por deputado e mês. Série agregada: EP de Newey-West (6 meses), EF de governo.\n\n"
    + comum.tabela_md(t.set_index("índice")) + "\n")

fig, ax = plt.subplots(figsize=(8, 3.8))
hs = np.array(DEFASAGENS)
for r_, desl, cor, rot in ((res, -0.12, "#1f4e79", "EF deputado × governo"),
                          (rest, 0.12, "#c55a11", "+ tendência por governo")):
    bs = np.array([r_[h][0] for h in DEFASAGENS])
    es = np.array([r_[h][1] for h in DEFASAGENS])
    ax.errorbar(hs + desl, bs, yerr=1.96 * es, fmt="o", color=cor, capsize=3, label=rot)
ax.legend(frameon=False, fontsize=8)
ax.axhline(0, color="#999", lw=0.8)
ax.axvline(0, color="#ddd", lw=0.8, ls=":")
ax.set_xticks(hs, [f"{h:+d}" if h else "0" for h in hs])
ax.set_xlabel("defasagem do custo (meses): negativo = custo DEPOIS (placebo); positivo = custo ANTES")
ax.set_ylabel("p.p. de apoio por 1 DP de ICG")
ax.set_title("Apoio da base hoje × ICG ajustado em outros meses (IC de 95%)", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(comum.RESULTADOS / "fig3_antes_e_depois.png", dpi=150)
print("\nTabela: resultados/tab4_direcao.md; figura: resultados/fig3_antes_e_depois.png")
