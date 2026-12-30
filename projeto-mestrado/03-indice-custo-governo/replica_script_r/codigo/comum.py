"""Construção da base e tema dos gráficos, compartilhados pela replicação.

Traduz o bloco `# Data ----` do script R `govandopp_congruent_government.R`
(gestão de coalizões no Brasil, 1988-2017).

Equivalências R -> Python usadas aqui:

- `readxl::read_excel(skip = 6)`            -> `pd.read_excel(header=6)`
- `stringr::str_pad(date, 7, pad = "0")`    -> `Series.str.pad(7, fillchar="0")`
- `zoo::as.yearmon()`                       -> `Period` mensal (`dt.to_period("M")`)
- `base::readRDS()`                         -> `pyreadr.read_r()`
- `stats::decompose(ts(...))$trend`         -> `seasonal_decompose(period=12).trend`
  (mesma média móvel centrada de ordem 12; deixa 6 NaN em cada ponta)
- `imputeTS::na.locf()`                     -> `ffill()` seguido de `bfill()`
  (o padrão do imputeTS é `na_remaining = "rev"`, que preenche as NAs iniciais
  de trás para frente; só `ffill` deixaria as 6 primeiras vazias)
- `scales::rescale(x, to = c(a, b))`        -> `_reescalar()`
- `dplyr::summarise_each(funs(if (is.numeric(.)) mean(., na.rm = TRUE)
  else first(.)))`                          -> `_resumir_mandatos()`
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PASTA = Path(__file__).resolve().parents[1]
DADOS = PASTA / "dados"
RESULTADOS = PASTA / "resultados"
# Os arquivos originais ainda estão na raiz do laboratório; procuramos lá como
# alternativa para o script rodar sem precisar mover nada.
RAIZ = PASTA.parents[1]

PLANILHA = "dataset_coalmngm_brazil_v8.xlsx"
ICG_RDS = "ICG_scores.rds"
GOVS_LA_RDS = "govs_LA.rds"

# Mandatos na ordem cronológica (o `ordered(case_when(...))` do R)
MANDATOS = [
    "Sarney", "Collor", "Itamar", "Cardoso 1", "Cardoso 2",
    "Lula 1", "Lula 2", "Rousseff 1", "Rousseff 2", "Temer 1",
]

# Colunas `coalpart_*` concatenadas para montar o nome da coalizão
PARTIDOS = (
    "DEM PAN PCdoB PDC PDS PDT PEN PHS PL PMDB PMN PP PPL PPS PR PRB PRN PROS "
    "PRP PRTB PSB PSC PSD PSDB PSDC PSL PSOL PST PSTU PT PTB PTC PTdoB PTN PV "
    "REDE SD"
).split()

# Variáveis numéricas que o R força com `as.numeric(as.character(.))`
NUMERICAS = ["month", "year", "coal_size", "pow_conc", "pow_conc2", "ideo_heter", "icn"]

# Bloco `dplyr::select(...)` do script R, na mesma ordem
COLUNAS = (
    "date_complete date_yearmon year month president term partypresid experience "
    # Ideologia
    "effort_coal abs_dist_pres_con abs_dist_coal_con "
    "ideo_dist_pres_con ideo_dist_pres_coal ideo_dist_coal_con "
    "tot_expen tot_amen cabinet_size "
    # Apoio nominal em cadeiras
    "cham_presp2 coal_seat coal_prop "
    # Medidas de proporcionalidade
    "cab_coal_OAM cab_coal cab_coal_gall cab_coal_altern "
    "coal_size qtt_part pow_conc ideo_heter "
    "pow_conc2 icn enpp av_cong_ideol tot_part "
    "gdp_m_real coal_PIE pres_PIE "
    "pres_pop"
).split()


def _arquivo(nome: str) -> Path:
    """Primeiro procura em dados/, depois na raiz do laboratório."""
    for caminho in (DADOS / nome, RAIZ / nome):
        if caminho.exists():
            return caminho
    raise SystemExit(
        f"Arquivo {nome} não encontrado em {DADOS} nem em {RAIZ}. "
        "Coloque a base original em dados/."
    )


def _ler_rds(nome: str) -> pd.DataFrame:
    import pyreadr

    return next(iter(pyreadr.read_r(_arquivo(nome)).values())).copy()


def _reescalar(x: pd.Series, para: tuple[float, float] = (0.0, 1.0)) -> pd.Series:
    """Equivalente a `scales::rescale()`: leva o mínimo e o máximo a `para`."""
    lo, hi = np.nanmin(x), np.nanmax(x)
    if hi == lo:
        return pd.Series(np.full(len(x), para[0]), index=x.index)
    return para[0] + (x - lo) * (para[1] - para[0]) / (hi - lo)


def _yearmon_para_periodo(x: pd.Series) -> pd.PeriodIndex:
    """Converte o yearmon do zoo (ano + (mês-1)/12, em float) para Period mensal."""
    v = pd.to_numeric(x).to_numpy()
    ano = np.floor(v + 1e-9).astype(int)
    mes = np.rint((v - ano) * 12).astype(int) + 1
    datas = pd.to_datetime(pd.DataFrame({"year": ano, "month": mes, "day": 1}))
    return pd.DatetimeIndex(datas).to_period("M")


def _derivar(df: pd.DataFrame) -> pd.DataFrame:
    """O bloco `mutate(...)` que o script R repete nas duas leituras da planilha."""
    df = df[df["term"].notna()].copy()

    # Datas legíveis: "1 1988" -> "01 1988" -> 1988-01
    df["date"] = df["date"].astype(str).str.pad(7, side="left", fillchar="0")
    df["date_complete"] = pd.to_datetime("01 " + df["date"], format="%d %m %Y")
    df["date_yearmon"] = df["date_complete"].dt.to_period("M")

    for col in NUMERICAS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Distâncias ideológicas em valor absoluto
    df["abs_dist_pres_con"] = df["ideo_dist_pres_con"].abs()
    df["abs_dist_pres_coal"] = df["ideo_dist_pres_coal"].abs()
    df["abs_dist_coal_con"] = df["ideo_dist_coal_con"].abs()
    df["effort_coal"] = df["abs_dist_pres_con"] - df["abs_dist_coal_con"]

    # Participação de cada lado no orçamento e no ministério (PIE).
    # Antes de 1995 tot_expen é zero, então o quociente sai NaN (igual ao R).
    with np.errstate(invalid="ignore", divide="ignore"):
        df["coal_PIE"] = (
            df["coal_expen"] / df["tot_expen"]
            + (df["tot_min_parties"] - df["cont_pres"]) / df["tot_min_parties"]
        ) / 2
        df["pres_PIE"] = (
            df["prep_expen"] / df["tot_expen"] + df["cont_pres"] / df["tot_min_parties"]
        ) / 2

    df["term"] = pd.Categorical(df["term"], categories=MANDATOS, ordered=True)
    return df


def _nome_coalizao(df: pd.DataFrame) -> pd.Series:
    """Concatena as colunas `coalpart_*` ("PT-", "PMDB-", ...) em "PT-PMDB-...".

    No R isso é um `rowwise() + paste()` seguido de `gsub("NA", "")`,
    `gsub(" ", "")` e `str_sub(..., 1, -2)` para tirar o hífen final.
    """
    colunas = [f"coalpart_{p}" for p in PARTIDOS]
    partes = df[colunas].astype("object")
    junto = partes.apply(
        lambda linha: "".join(str(v) for v in linha if pd.notna(v)).replace(" ", ""),
        axis=1,
    )
    return junto.str.replace(r"-$", "", regex=True)


def carregar_coalmngm() -> pd.DataFrame:
    """`coalmngm_brazil`: a planilha v8 com as variáveis derivadas e selecionadas."""
    bruto = pd.read_excel(_arquivo(PLANILHA), header=6)
    return _derivar(bruto)[COLUNAS].reset_index(drop=True)


def carregar_icg() -> pd.DataFrame:
    """`ICG.df`: os escores de custo de governo somados às variáveis da planilha.

    Reproduz, na ordem do R: o `left_join` por mês, `gdp_log` e `ICG.GDP`, a
    suavização de `coal_PIE` pela tendência da decomposição clássica, e a
    redistribuição de `ICG100` entre presidente e coalizão.
    """
    from statsmodels.tsa.seasonal import seasonal_decompose

    icg = _ler_rds(ICG_RDS)
    icg["date_yearmon"] = _yearmon_para_periodo(icg["date_yearmon"])

    bruto = pd.read_excel(_arquivo(PLANILHA), header=6)
    planilha = _derivar(bruto)
    planilha["coalition_name"] = _nome_coalizao(planilha)
    colunas = COLUNAS.copy()
    colunas.insert(colunas.index("tot_expen"), "coalition_name")
    planilha = planilha[colunas].drop(columns="date_complete")

    df = icg.merge(planilha, on="date_yearmon", how="left")

    df["gdp_log"] = np.log(df["gdp_m_real"] + 1)
    df["ICG.GDP"] = _reescalar(df["ICG100"] / df["gdp_log"], para=(10, 100))

    # Suaviza a série: fica só a tendência, e as 6 NaN de cada ponta são
    # preenchidas com o valor válido mais próximo.
    tendencia = seasonal_decompose(df["coal_PIE"].to_numpy(), model="additive", period=12).trend
    df["coal_PIE"] = pd.Series(tendencia, index=df.index).ffill().bfill()

    df["pres_PIE"] = 1 - df["coal_PIE"]
    df["ICG_pres"] = df["ICG100"] * df["pres_PIE"]
    df["ICG_coal"] = df["ICG100"] * df["coal_PIE"]
    df["term"] = df["term"].astype(str).str.replace("Temer 1", "Temer", regex=False)
    return df


def _resumir_mandatos(g: pd.DataFrame) -> pd.Series:
    """Média das numéricas e primeiro valor das demais (o `summarise_each` do R)."""
    return pd.Series(
        {
            col: g[col].mean() if pd.api.types.is_numeric_dtype(g[col]) else g[col].iloc[0]
            for col in g.columns
        }
    )


def carregar_mandatos(icg: pd.DataFrame | None = None) -> pd.DataFrame:
    """`mandatos`: início, fim e médias de cada mandato."""
    icg = carregar_icg() if icg is None else icg
    chave = icg["term"]
    limites = icg.groupby(chave, sort=False)["date_yearmon"].agg(start="first", end="last")
    medias = (
        icg.drop(columns=["term", "date_yearmon"])
        .groupby(chave, sort=False)
        .apply(_resumir_mandatos, include_groups=False)
    )
    return limites.join(medias).reset_index()


# ---------------------------------------------------------------------------
# Tema dos gráficos
#
# O original usa `theme_bw(base_family = "Palatino")` em escala de cinza. Aqui
# os eixos seguem o mesmo desenho discreto, com Palatino quando disponível.
# ---------------------------------------------------------------------------

AZUL, LARANJA = "#2a78d6", "#eb6834"  # slots 1 e 2 da paleta categórica
CINZA_ESCURO, CINZA_CLARO = "#4a4a48", "#a6a5a0"  # alternância entre mandatos
TEXTO, TEXTO2 = "#0b0b0b", "#52514e"
GRADE, SUPERFICIE = "#e5e5e5", "#ffffff"

FONTE = ["Palatino Linotype", "Palatino", "Book Antiqua", "Georgia", "serif"]


def tema(ax, grade: str = "y") -> None:
    """Grade e eixos recessivos, como o `theme_bw()` enxuto do original."""
    if grade:
        ax.grid(axis=grade, color=GRADE, lw=0.8)
        ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#bbbbbb")
    ax.tick_params(colors=TEXTO2, length=0)
    for rotulo in (ax.xaxis.label, ax.yaxis.label):
        rotulo.set_color(TEXTO2)


def anos(ax, passo: int = 2) -> None:
    """Eixo de tempo rotulado por ano (o `scale_x_yearmon(format = "%Y")`)."""
    import matplotlib.dates as mdates

    ax.xaxis.set_major_locator(mdates.YearLocator(passo))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def para_timestamp(x: pd.Series) -> pd.Series:
    """Period mensal -> Timestamp, que é o que o eixo do matplotlib entende."""
    return x.dt.to_timestamp() if isinstance(x.dtype, pd.PeriodDtype) else x


def configurar_matplotlib() -> None:
    import matplotlib

    matplotlib.use("Agg")
    matplotlib.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": FONTE,
            "font.size": 10,
            "axes.facecolor": SUPERFICIE,
            "figure.facecolor": SUPERFICIE,
            "savefig.facecolor": SUPERFICIE,
        }
    )
