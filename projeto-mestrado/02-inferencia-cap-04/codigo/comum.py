"""Funções usadas pelos experimentos do cap. 4.

Os dados são os mesmos do 01-experimentos-caps-02-03: o painel deputado × ano, os pagamentos por deputado
e por dia e as votações do chamberofdeputiesBrazil. Este módulo carrega o `comum.py` daquela pasta e
acrescenta as ferramentas de inferência (erro-padrão, t, valor-p, intervalo de confiança, F).
Para montar ou atualizar os dados, rode antes `python ../01-experimentos-caps-02-03/codigo/00_montar_painel.py`
(o rodar_tudo.py desta pasta já faz isso).
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

PASTA = Path(__file__).resolve().parent.parent
PASTA_01 = PASTA.parent / "01-experimentos-caps-02-03"


def _carregar(nome, arquivo):
    spec = importlib.util.spec_from_file_location(nome, arquivo)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


# Tudo o que o comum da pasta 01 tem (gold(), carregar_painel(), br(), constantes...) vale aqui também.
_base = _carregar("comum_01", PASTA_01 / "codigo" / "comum.py")
globals().update({k: v for k, v in vars(_base).items() if not k.startswith("__")})
# os nomes usados neste arquivo, explícitos (o update acima já os trouxe; isto só deixa claro de onde vêm)
from comum_01 import (ANO_EC86, DADOS, JANELA_VOTO, MIN_VOTOS_ANO, PAGAMENTOS, br,  # noqa: E402,F401
                      carregar_painel)

PASTA = Path(__file__).resolve().parent.parent          # (o update acima trouxe o PASTA da 01; volta o desta)
RESULTADOS = PASTA / "resultados"
RESULTADOS.mkdir(exist_ok=True)
PRIMEIROS_ANOS = (2015, 2019, 2023)   # 1º ano de cada legislatura: estreantes sem emenda


def script_01(arquivo: str):
    """Carrega um script da pasta 01 como módulo (ex.: '06_pagamento_e_voto.py'), para reusar as funções."""
    return _carregar("s01_" + arquivo[:2], PASTA_01 / "codigo" / arquivo)


def mqo(formula: str, dados: pd.DataFrame, cov: str = "nonrobust", grupos=None, maxlags=None):
    """MQO com a matriz de variância escolhida.

    cov='nonrobust': a do cap. 4 (hipóteses RLM.1 a RLM.6: erros com a mesma variância e independentes);
    cov='HC1': robusta à heteroscedasticidade (cap. 8);
    cov='cluster': agrupada (grupos = uma ou duas colunas; prévia dos caps. 13-14);
    cov='HAC': Newey-West, para séries de tempo (cap. 12)."""
    m = smf.ols(formula, data=dados)
    if cov == "cluster":
        return m.fit(cov_type="cluster", cov_kwds={"groups": grupos})
    if cov == "HAC":
        return m.fit(cov_type="HAC", cov_kwds={"maxlags": maxlags})
    return m.fit(cov_type=cov)


def codigos(*colunas):
    """Grupos para erro-padrão agrupado: uma coluna vira um vetor de inteiros; duas, uma matriz n × 2."""
    cods = [pd.Series(c).astype("category").cat.codes.to_numpy() for c in colunas]
    return cods[0] if len(cods) == 1 else np.column_stack(cods)


def mqo_residuos(res: pd.DataFrame, y: str, xs: list, cov="nonrobust", grupos=None):
    """MQO de resíduo em resíduo (depois do atalho de FWL, comum.tirar_medias), sem constante.

    Aviso: com cov='nonrobust', o statsmodels não sabe quantas dummies foram tiradas e usa gl = n - k. O
    certo seria descontar também as dummies; com 1 milhão de linhas e 4 mil dummies a diferença é de 0,2%."""
    m = sm.OLS(res[y], res[xs])
    return m.fit(cov_type="cluster", cov_kwds={"groups": grupos}) if cov == "cluster" else m.fit(cov_type=cov)


def valor_critico(alfa: float, gl: float, bilateral: bool = True) -> float:
    """c tal que P(|T| > c) = alfa (bilateral) ou P(T > c) = alfa (unilateral), com T ~ t(gl)."""
    return stats.t.ppf(1 - alfa / 2 if bilateral else 1 - alfa, gl)


def linha(m, termo, nome=None, casas=4):
    """coeficiente, erro-padrão, t, valor-p e IC de 95% de um termo, numa linha de texto."""
    b, ep = m.params[termo], m.bse[termo]
    lo, hi = m.conf_int().loc[termo]
    return (f"{(nome or termo):26s} b = {br(b, casas):>9s}   ep = {br(ep, casas):>8s}   t = {br(m.tvalues[termo], 2):>7s}"
            f"   valor-p = {valor_p(m.pvalues[termo]):>7s}   IC95 = [{br(lo, casas)}; {br(hi, casas)}]")


def valor_p(p: float) -> str:
    return "< 0,001" if p < 0.001 else br(p, 3)


# ---------------------------------------------------------------- as amostras dos experimentos da pasta 01
CONTROLES = "na_base + lider + pres_comissao"
F_EXP1 = "apoio_gov ~ pos_ec86 + na_base"
F_EXP2 = f"apoio_gov ~ exec_pag + {CONTROLES} + C(ano)"
PERIODOS_DIA = {"Temer": (2016, 2018), "Bolsonaro": (2020, 2022), "Lula 3": (2024, 2025)}
GOVERNOS_EXP2 = {"Temer": (2016, 2018), "Bolsonaro": (2019, 2022), "Lula 3": (2023, 2026)}


def painel_exp1():
    """Experimento 1: deputado × ano com 20+ votações, 2007-2026."""
    d = carregar_painel()
    d = d[d["n_votos"] >= MIN_VOTOS_ANO].copy()
    d["pos_ec86"] = (d["ano"] >= ANO_EC86).astype(int)
    return d.reset_index(drop=True)


def painel_exp2():
    """Experimentos 2 e 5: deputado × ano com cota autorizada, 2015-2026."""
    d = carregar_painel()
    d = d[(d["ano"] >= ANO_EC86) & (d["n_votos"] >= MIN_VOTOS_ANO) & (d["autorizado_mi"] > 0)].copy()
    d["exec_pag"] = d["pago_mi"] / d["autorizado_mi"]
    return d.reset_index(drop=True)


def painel_dia_metade(governo):
    """Amostra das Lições 5.3-5.5 da pasta 01, num governo."""
    d = painel_exp2()
    a, b = PERIODOS_DIA[governo]
    d = d[~d["ano"].isin(PRIMEIROS_ANOS) & d["ano"].between(a, b) & d["governo"].eq(governo)]
    return d.dropna(subset=["dia_metade"]).reset_index(drop=True)


def f_dia_metade(d, extra=""):
    caminho = " + frac_ff + frac_pix" if d["frac_pix"].std() > 0 else " + frac_ff"
    return f"dia_metade ~ apoio_gov + {CONTROLES}{caminho} + C(ano){extra}"


def anual_exp4():
    """Experimento 4 da pasta 01: apoio médio por ano, proporcionalidade das pastas e fatia discricionária."""
    s04 = script_01("04_outras_moedas.py")
    s = pd.read_csv(DADOS / "siga_por_rp_ano.csv")
    emp = s.pivot(index="ano", columns="rp", values="valor_empenhado").fillna(0.0)
    emp["frac_discr"] = (emp.get(8, 0) + emp.get(9, 0)) / emp.sum(axis=1)
    d = carregar_painel()
    d = d[d["n_votos"] >= MIN_VOTOS_ANO]
    a = d.groupby("ano")["apoio_gov"].mean().to_frame().join(s04.proporcionalidade_por_ano())
    return a.join(emp[["frac_discr"]]).reset_index()


def deputado_votacao():
    """Deputado × votação (2016-2026) com o pago nos 30 dias antes e depois (Experimento 6 da pasta 01)."""
    e6 = script_01("06_pagamento_e_voto.py")
    p2 = pd.read_parquet(PAGAMENTOS)
    v = e6.votos()
    v["pago_antes"], v["pago_depois"] = e6.somas_na_janela(v, p2, JANELA_VOTO)
    return v, p2, e6
