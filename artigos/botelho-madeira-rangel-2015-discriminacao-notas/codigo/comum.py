"""Funções e listas de variáveis compartilhadas pela replicação.

Traduz para Python o do-file mestre `replicate_tables_vfinal_AEJ.do` do pacote
openICPSR 113617 (Botelho, Madeira e Rangel, 2015, AEJ: Applied).

Estimadores:
- MQO com efeito fixo de turma (`xtreg, fe cluster(fe_class)`): pyfixest, com a
  mesma correção de pequena amostra do Stata (efeitos fixos aninhados no cluster).
- IV com efeito fixo de turma por GMM em dois passos (`xtivreg2, fe gmm robust
  cluster(fe_class)`): transformação within por turma e linearmodels.IVGMM com
  matriz de pesos e variância agrupadas por turma, sem correção de graus de
  liberdade (padrão do xtivreg2 sem a opção `small`).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

PASTA = Path(__file__).resolve().parents[1]
DADOS = PASTA / "dados" / "racial_discrimination_grading_AEJ.dta"
RESULTADOS = PASTA / "resultados"
CLUSTER = "fe_class"

# Macros globais do do-file mestre
CHILDRACE_NW = ["rstd_brown", "rstd_black", "rstd_othrace"]
CHILDDEMOG = ["mstd_boy", "rstd_age", "rstd_age_sq"]
PARENT_SES = (
    "I_noparQUEST pq_momnoschool pq_momchs pq_momincoll pq_momccoll pq_DKmomschool "
    "pq_momage16to24 pq_momage25to34 pq_momage45to59 pq_momage60up pq_DKmomage "
    "pq_mombornSPs pq_mombornabroad pq_DKmomborn pq_homeown pq_DKhomeown "
    "nr_autos Inr_autos nr_wcs Inr_wcs"
).split()
PG = ["pastMATgrade"]
ALTSCORES = (
    "repeat2010 IpresarespM2009 IpresarespM2008 IpresarespM2007 "
    "IpresarespL2009 IpresarespL2008 IpresarespL2007"
).split()
BEHAV_PARENT = (
    "pq_goodbehavior pq_badbehavior pq_DKbehavior pq_higheffort pq_loweffort "
    "pq_DKeffort pq_interestlvl pq_DKinterestlvl"
).split()
BEHAV_TEACH = ["nb1_EFI2010", "nb2_EFI2010", "pfb1_LPT2010", "pfb2_LPT2010"]
BEHAV_SELF = "sq_nskipclasses sq_DKskip sq_procastinate sq_DKprocastinate sq_MATolymp".split()
BEHAV = BEHAV_PARENT + BEHAV_TEACH + BEHAV_SELF


def scores(ordem: int) -> list[str]:
    """Polinômio na nota de Matemática, interações com Leitura e nota de Leitura."""
    pot = ["", "_sq", "_3", "_4"][:ordem]
    return [f"zscore_mat2010{p}" for p in pot] + [f"interzscore_mat2010{p}" for p in pot] + ["zscore_lp2010"]


def instrumentos(ordem: int) -> list[str]:
    """Notas de anos anteriores (SARESP) usadas como instrumentos."""
    pot = ["", "_sq", "_3", "_4"][:ordem]
    return (
        [f"presarespMAT{p}" for p in pot]
        + [f"interpresarespMAT{p}" for p in pot]
        + ["presarespLPT", "profic_cien2008"]
    )


# Controles do modelo completo (coluna 7 da Tabela 1), na ordem do do-file
CONTROLES_COMPLETOS = CHILDDEMOG + PG + ALTSCORES + PARENT_SES + BEHAV


def carregar() -> pd.DataFrame:
    if not DADOS.exists():
        raise SystemExit(
            f"Base não encontrada em {DADOS}. Baixe o pacote no openICPSR (113617) e coloque o .dta em dados/."
        )
    df = pd.read_stata(DADOS, convert_categoricals=False)
    return df.astype({c: "float64" for c in df.columns if c not in ("student_id",)})


@dataclass
class Resultado:
    coef: pd.Series
    vcov: pd.DataFrame
    nobs: int
    nclusters: int
    j_stat: float | None = None
    j_pval: float | None = None
    estat_teste: str = "F"  # "F" para MQO (Stata `test` após xtreg); "chi2" para IV (após xtivreg2)

    def se(self, var: str) -> float:
        return float(np.sqrt(self.vcov.loc[var, var]))

    def teste_conjunto(self, variaveis: list[str]) -> tuple[float, float]:
        """Teste de Wald de que os coeficientes são todos zero (como o `test` do Stata).

        Variáveis omitidas por colinearidade são descartadas, como o Stata faz.
        """
        from scipy import stats

        v = [x for x in variaveis if x in self.coef.index and self.vcov.loc[x, x] > 0]
        b = self.coef[v].to_numpy()
        V = self.vcov.loc[v, v].to_numpy()
        w = float(b @ np.linalg.pinv(V) @ b)
        q = np.linalg.matrix_rank(V)
        if self.estat_teste == "F":
            f = w / q
            return f, float(stats.f.sf(f, q, self.nclusters - 1))
        return w, float(stats.chi2.sf(w, q))

    def combinacao(self, pesos: dict[str, float]) -> tuple[float, float]:
        """Combinação linear dos coeficientes e seu erro-padrão (como o `lincom`)."""
        g = pd.Series(0.0, index=self.coef.index)
        for k, w in pesos.items():
            g[k] = w
        est = float(g @ self.coef)
        se = float(np.sqrt(g @ self.vcov @ g))
        return est, se


def ols_fe(df: pd.DataFrame, y: str, x: list[str], fe: bool = True, const: bool = True) -> Resultado:
    import pyfixest as pf

    rhs = " + ".join(x)
    if fe:
        formula = f"{y} ~ {rhs} | {CLUSTER}"
    else:
        formula = f"{y} ~ {rhs}" if const else f"{y} ~ 0 + {rhs}"
    fit = pf.feols(formula, data=df, vcov={"CRV1": CLUSTER})
    coef = fit.coef()
    vcov = pd.DataFrame(fit._vcov, index=coef.index, columns=coef.index)
    return Resultado(coef, vcov, int(fit._N), int(df[CLUSTER].nunique()))


def _demean(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    sub = df[cols]
    return sub - sub.groupby(df[CLUSTER]).transform("mean")


def _sem_colineares(dm: pd.DataFrame, exog: list[str], fixas: list[str]) -> list[str]:
    """Mantém as colunas de `exog` linearmente independentes entre si e de `fixas`.

    Percorre as variáveis na ordem dada e descarta as que são combinação linear das
    anteriores, como o Stata faz ao omitir variáveis colineares.
    """
    cols = exog + fixas
    X = dm[cols].to_numpy()
    X = X / np.maximum(X.std(axis=0), 1e-12)
    R = np.linalg.qr(X, mode="r")
    diag = np.abs(np.diag(R))
    manter = [c for c, d in zip(exog, diag[: len(exog)]) if d > 1e-8 * diag.max()]
    omitidas = [c for c in exog if c not in manter]
    if omitidas:
        print(f"  omitidas por colinearidade: {omitidas}")
    return manter


def iv_fe_gmm(df: pd.DataFrame, y: str, exog: list[str], endog: list[str], instr: list[str]) -> Resultado:
    """Equivalente a `xtivreg2 y exog (endog = instr), fe gmm robust cluster(fe_class)`."""
    from linearmodels.iv import IVGMM

    # Como o xtivreg2, descarta turmas com um único aluno (não contribuem após a
    # transformação within, mas entrariam na contagem de observações e clusters)
    tamanho = df.groupby(CLUSTER)[CLUSTER].transform("size")
    df = df[tamanho > 1]
    cols = list(dict.fromkeys([y] + exog + endog + instr))
    dm = _demean(df, cols)
    # Remove regressoras exógenas colineares (o xtivreg2 as descarta), mantendo a ordem
    exog = _sem_colineares(dm, exog, instr)
    clusters = df[CLUSTER].to_numpy()
    # Padroniza as colunas: polinômios de quarta ordem em escala IRT (~10^9) quebram
    # o teste de posto do linearmodels. O GMM é invariante a essa mudança de escala;
    # os coeficientes e a variância são convertidos de volta abaixo.
    escala = dm.std().replace(0, 1.0)
    dz = dm / escala
    mod = IVGMM(dz[y], dz[exog], dz[endog], dz[instr], weight_type="clustered", clusters=clusters)
    fit = mod.fit(cov_type="clustered", clusters=clusters, debiased=False)
    j = fit.j_stat
    fator = escala[y] / escala[fit.params.index]
    params = fit.params * fator
    cov = fit.cov * np.outer(fator, fator)
    return Resultado(
        params,
        cov,
        int(fit.nobs),
        int(pd.Series(clusters).nunique()),
        j_stat=float(j.stat),
        j_pval=float(j.pval),
        estat_teste="chi2",
    )


def efeito_marginal_prof(res: Resultado, df: pd.DataFrame, ordem: int, sufixo: tuple[str, str] = ("", "")) -> tuple[float, float]:
    """Efeito marginal da nota de Matemática avaliado na média dos alunos negros.

    d/dz [sum_k b_k z^k + sum_k c_k z^k * lp] = sum_k k z^(k-1) (b_k + c_k lp),
    com z na média dos alunos negros e lp na média da amostra. Essa escolha
    reproduz os números publicados; usar lp na média dos negros dá valores
    ligeiramente menores (0,204 contra 0,208 na coluna 4 da Tabela 1).
    `sufixo` = (prefixo, sufixo) dos nomes das variáveis interagidas na Tabela 4.
    """
    pre, suf = sufixo
    z = df.loc[df.rstd_black == 1, "zscore_mat2010"].mean()
    lp = df.zscore_lp2010.mean()
    pot = ["", "_sq", "_3", "_4"][:ordem]
    pesos = {}
    for k, p in enumerate(pot, start=1):
        d = k * z ** (k - 1)
        pesos[f"{pre}zscore_mat2010{p}{suf}"] = d
        pesos[f"{pre}interzscore_mat2010{p}{suf}"] = d * lp
    return res.combinacao(pesos)


def estrelas(coef: float, se: float) -> str:
    from scipy import stats

    p = 2 * stats.norm.sf(abs(coef / se))
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def fmt(coef: float, se: float) -> str:
    return f"{coef:.3f}{estrelas(coef, se)} ({se:.3f})"
