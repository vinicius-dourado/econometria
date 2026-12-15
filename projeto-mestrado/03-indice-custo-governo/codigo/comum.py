"""Funções e constantes usadas por todos os scripts da pasta 03 (Índice de Custo de Governo).

Fontes:
- dados dos autores: pacote de replicação de Pereira, Bertholini e Melo (2022) no Harvard Dataverse
  (doi:10.7910/DVN/IEK5UG, licença CC0). Baixado para dados/ (fora do Git);
- dados públicos para estender a série, guardados em insumos/ (versionados, são pequenos):
  gasto mensal por órgão do Portal da Transparência, linha do tempo dos ministérios, IPCA do Banco Central
  e o pagamento mensal das emendas individuais (RP-6), agregado do gold do emendas-parlamentares.
"""
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")  # salva figuras em arquivo, sem abrir janelas
import numpy as np
import pandas as pd

PASTA = Path(__file__).resolve().parent.parent
DADOS = PASTA / "dados"
INSUMOS = PASTA / "insumos"
RESULTADOS = PASTA / "resultados"
for p in (DADOS, RESULTADOS):
    p.mkdir(exist_ok=True)

# Pacote de replicação (Harvard Dataverse). O id de cada arquivo vem da API do Dataverse.
DATAVERSE = "https://dataverse.harvard.edu/api/access/datafile/{id}"
ARQUIVOS_DATAVERSE = {
    "dataset_coalmngm_brazil_v8.xlsx": (6154260, "4d22f66682d57a4dfcc5fd6d28c68650"),
    "ICG_scores.rds": (6154259, "c5ee97645e8bbb017db182a82e3e3c38"),
    "govandopp_congruent_government.R": (6154257, "c41ef51c3f0f187ff751fa325096bb6a"),
}

# Período do artigo da RAP (Bertholini e Pereira, 2017): janeiro de 1995 a dezembro de 2013, 228 meses
INICIO_BASE, FIM_BASE = "1995-01", "2013-12"
# Pesos (cargas fatoriais) publicados na RAP, na ordem ministérios, gasto ministerial, emendas
PESOS_RAP = {"ministerios": 0.619, "gasto": 0.608, "emendas": 0.497}
VARIANCIA_RAP = 0.708
# Médias por mandato publicadas na RAP (Tabela/texto da seção de resultados), em pontos do ICG (0 a 100)
MEDIAS_RAP = {"FHC 1": 14.1, "FHC 2": 37.2, "Lula 1": 63.3, "Lula 2": 69.1, "Dilma 1": 76.0}
# Médias por mandato publicadas em Pereira, Bertholini e Melo (2022/2023), Government and Opposition (1995-2016)
MEDIAS_GO = {"FHC 1": 36.0, "FHC 2": 59.5, "Lula 1": 90.6, "Lula 2": 95.2, "Dilma 1": 88.1, "Dilma 2": 58.0,
             "Temer": 15.4}

# Mandatos (mês de início). Dilma 2 vai até o afastamento (maio de 2016), como nos dados dos autores.
MANDATOS = [("FHC 1", "1995-01"), ("FHC 2", "1999-01"), ("Lula 1", "2003-01"), ("Lula 2", "2007-01"),
            ("Dilma 1", "2011-01"), ("Dilma 2", "2015-01"), ("Temer", "2016-05"), ("Bolsonaro", "2019-01"),
            ("Lula 3", "2023-01")]
# Partido do presidente (para separar ministros do partido do presidente dos aliados). Bolsonaro saiu do PSL em
# 19/11/2019 e ficou sem partido até filiar-se ao PL em 30/11/2021.
PARTIDO_PRESIDENTE = [("1995-01-01", "PSDB"), ("2003-01-01", "PT"), ("2016-05-12", "PMDB"), ("2019-01-01", "PSL"),
                      ("2019-11-19", None), ("2021-11-30", "PL"), ("2023-01-01", "PT")]
ANO_IMPOSITIVA = 2014   # LDO 2014 (Lei 12.919/2013, art. 52): execução obrigatória das emendas individuais


def mandato(datas: pd.Series) -> pd.Series:
    """Nome do mandato presidencial de cada mês."""
    inicios = pd.to_datetime([m[1] for m in MANDATOS])
    idx = np.searchsorted(inicios.values, pd.to_datetime(datas).values, side="right") - 1
    nomes = np.array([m[0] for m in MANDATOS])
    return pd.Series(np.where(idx >= 0, nomes[idx.clip(0)], None), index=datas.index)


def baixar_dataverse(nome: str) -> Path:
    """Baixa um arquivo do pacote de replicação (se ainda não estiver em dados/) e confere o MD5."""
    import hashlib
    destino = DADOS / nome
    fid, md5 = ARQUIVOS_DATAVERSE[nome]
    if not destino.exists():
        import urllib.request
        print(f"Baixando {nome} do Harvard Dataverse...")
        try:
            urllib.request.urlretrieve(DATAVERSE.format(id=fid), destino)
        except Exception as e:  # rede bloqueada etc.
            sys.exit(f"Não consegui baixar {nome} ({e}). Baixe à mão de "
                     f"https://doi.org/10.7910/DVN/IEK5UG e ponha em {DADOS}/")
    if hashlib.md5(destino.read_bytes()).hexdigest() != md5:
        sys.exit(f"{destino} não confere com o MD5 publicado no Dataverse ({md5}).")
    return destino


def padronizar(Z: pd.DataFrame, media=None, dp=None):
    """Subtrai a média e divide pelo desvio-padrão (escore z). Devolve também média e dp usados."""
    media = Z.mean() if media is None else media
    dp = Z.std() if dp is None else dp
    return (Z - media) / dp, media, dp


def componente_principal(Zs: pd.DataFrame):
    """Primeiro componente principal da matriz de correlação.

    Devolve (cargas, fração da variância explicada). O sinal de um autovetor é arbitrário: escolhemos o que
    faz a soma das cargas ser positiva (índice maior = custo maior)."""
    C = np.corrcoef(Zs.dropna().T.values)
    autovalores, autovetores = np.linalg.eigh(C)       # eigh devolve em ordem crescente
    v = autovetores[:, -1]
    v = v * np.sign(v.sum())
    return pd.Series(v, index=Zs.columns), autovalores[-1] / autovalores.sum()


def reescalar(s: pd.Series, minimo=None, maximo=None) -> pd.Series:
    """Leva a série para a escala 0 a 100: (s - mín) / (máx - mín) × 100. Com mín e máx de outro período,
    valores fora daquele intervalo ficam abaixo de 0 ou acima de 100."""
    minimo = s.min() if minimo is None else minimo
    maximo = s.max() if maximo is None else maximo
    return (s - minimo) / (maximo - minimo) * 100


def suavizar(s: pd.Series) -> pd.Series:
    """Média móvel centrada 2×12 (o filtro da função decompose do R, que os autores usam no script de 2022).

    Tira a sazonalidade do gasto (dezembro é muito maior que os outros meses). Nos 6 primeiros e nos 6
    últimos meses a janela centrada não cabe; ali usamos a média simples dos meses disponíveis a até 6 meses
    de distância (janela assimétrica, de 7 a 12 meses)."""
    pesos = np.r_[0.5, np.ones(11), 0.5] / 12
    v = s.to_numpy(dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if 6 <= i < len(v) - 6:
            out[i] = (v[i - 6:i + 7] * pesos).sum()
        else:
            out[i] = np.nanmean(v[max(0, i - 6):i + 7])
    return pd.Series(out, index=s.index)


def deflator_ipca(datas: pd.Series, base: str = "2014") -> pd.Series:
    """Fator que leva um valor nominal do mês para reais médios do ano-base (IPCA, série 433 do BCB,
    jan/1995 a nov/2026). Para ir de reais do ano-base para nominal, divida por este fator."""
    ipca = pd.read_csv(INSUMOS / "ipca_mensal_bcb433.csv")
    ipca["data"] = pd.to_datetime(dict(year=ipca.ano, month=ipca.mes, day=1))
    ipca["indice"] = (1 + ipca.ipca_var_pct / 100).cumprod()
    nivel_base = ipca.loc[ipca.data.dt.year == int(base), "indice"].mean()
    fator = nivel_base / ipca.set_index("data")["indice"]
    return pd.to_datetime(datas).map(fator)


def br(x, casas: int = 1) -> str:
    """Número com vírgula decimal."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/d"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def tabela_md(df: pd.DataFrame, casas: int = 1) -> str:
    """DataFrame em tabela Markdown, com vírgula decimal."""
    cab = "| " + " | ".join([df.index.name or ""] + [str(c) for c in df.columns]) + " |"
    sep = "|" + "---|" * (len(df.columns) + 1)
    linhas = [cab, sep]
    for i, r in df.iterrows():
        linhas.append("| " + " | ".join([str(i)] + [br(v, casas) if isinstance(v, (int, float, np.floating))
                                                      else str(v) for v in r.values]) + " |")
    return "\n".join(linhas)
