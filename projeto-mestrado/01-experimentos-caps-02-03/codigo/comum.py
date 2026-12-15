"""Funções usadas por todos os experimentos desta pasta.

Duas fontes:
- votações, gabinetes e cargos: repositório `chamberofdeputiesBrazil`. Clone-o ao lado deste
  repositório ou aponte a variável de ambiente CHAMBER_DIR para ele;
- emendas: o gold do `emendas-parlamentares`, no bucket gs://dados-emendas-parlamentares/data/gold.
  O acesso usa a conta de serviço só de leitura da variável GCS_SA_KEY_JSON (ou GOLD_DIR, uma cópia local).
  A cópia baixada fica em dados/gold/. Para pegar o gold mais novo, apague essa pasta ou rode com
  GOLD_ATUALIZAR=1.
"""
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # salva figuras em arquivo, sem abrir janelas
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

PASTA = Path(__file__).resolve().parent.parent
RESULTADOS = PASTA / "resultados"
DADOS = PASTA / "dados"
RESULTADOS.mkdir(exist_ok=True)
DADOS.mkdir(exist_ok=True)

CHAMBER = Path(os.environ.get("CHAMBER_DIR", PASTA.parents[2] / "chamberofdeputiesBrazil")).resolve()
PAINEL = DADOS / "painel_deputado_ano.parquet"
PAGAMENTOS = DADOS / "pagamentos_rp6_dia.parquet"

# Datas e limites usados nas análises (constantes nomeadas, nunca números soltos no meio do código)
ANO_EC86 = 2015            # EC 86/2015 (17/03/2015). Atenção: a execução obrigatória já valia em 2014 pela LDO 2014
                           # (Lei 12.919/2013, art. 52); ver 02-inferencia-cap-04/METODOS.md
ANO_EC100 = 2020           # EC 100/2019: bancada impositiva a partir do orçamento de 2020
ANOS_RP9 = (2020, 2022)    # emendas de relator (RP-9), até o julgamento do STF em dez./2022
MIN_VOTOS_ANO = 20         # mínimo de votações no ano para calcular a taxa de apoio do deputado
ORIENTACAO_PRINCIPAL = ("1_oficial", "2_bancada_governo")   # convenção do chamberofdeputiesBrazil

# Calendário do pagamento (experimentos 5 e 6)
INICIO_PAGAMENTOS = pd.Timestamp("2016-01-01")   # as emendas de 2015 (1º ano impositivo) são pagas de 2016 em diante
SUSPENSAO_STF = (pd.Timestamp("2024-08-14"), pd.Timestamp("2024-12-02"))   # Dino suspende / libera com condições
# 1º turno das eleições. A Lei 9.504/1997 (art. 73, VI, a) veda transferências voluntárias da União a estados
# e municípios nos 3 meses antes do pleito, com exceções; o pagamento das emendas se concentra antes disso.
ELEICOES = {2016: "2016-10-02", 2018: "2018-10-07", 2020: "2020-11-15", 2022: "2022-10-02",
            2024: "2024-10-06", 2026: "2026-10-04"}
JANELA_VOTO = 30            # dias antes (e depois, no placebo) de cada votação, no nível do deputado
JANELA_AGREGADA = 7         # dias antes (e depois) das votações, na série diária do total pago
MARGEM_CHAVE = 0.10         # votação-chave: margem menor que 10% em relação ao quórum exigido (desenho 6-c.1)


def usar_chamber():
    """Deixa o pacote `analises` do chamberofdeputiesBrazil importável."""
    if not (CHAMBER / "analises").exists():
        sys.exit(f"Não achei o chamberofdeputiesBrazil em {CHAMBER}. Clone-o ou defina CHAMBER_DIR.")
    if str(CHAMBER) not in sys.path:
        sys.path.insert(0, str(CHAMBER))


BUCKET_GOLD = os.environ.get("GOLD_BUCKET", "dados-emendas-parlamentares/data/gold")
GOLD_LOCAL = Path(os.environ["GOLD_DIR"]) if os.environ.get("GOLD_DIR") else DADOS / "gold"


def _credencial_gcs():
    """Credencial da conta de serviço só de leitura, guardada na variável de ambiente GCS_SA_KEY_JSON
    (o JSON inteiro). Sem ela, usa o login padrão do gcloud (ADC), se houver."""
    import json
    v = os.environ.get("GCS_SA_KEY_JSON", "").strip()
    if not v:
        return None
    if v[:1] in "'\"" and v[-1:] == v[:1]:
        v = v[1:-1]
    return json.loads(v)


_ATUALIZADAS = set()


def gold(tabela: str) -> pd.DataFrame:
    """Lê uma tabela do gold do emendas-parlamentares (ex.: 'emendas/dim_emenda', 'dimensoes/deputado').

    Usa a cópia local em dados/gold/ se existir; senão baixa do bucket e guarda a cópia. O gold não vai
    para o Git (é dado do lake, regenerado pelo pipeline do emendas-parlamentares)."""
    destino = GOLD_LOCAL / tabela
    if os.environ.get("GOLD_ATUALIZAR") == "1" and tabela not in _ATUALIZADAS:
        import shutil
        shutil.rmtree(destino, ignore_errors=True)
        _ATUALIZADAS.add(tabela)
    if not (destino.exists() and any(destino.glob("*.parquet"))):
        import gcsfs
        fs = gcsfs.GCSFileSystem(token=_credencial_gcs())
        origem = f"{BUCKET_GOLD}/{tabela}"
        arquivos = [origem + ".parquet"] if fs.exists(origem + ".parquet") else \
            [f for f in fs.find(origem) if f.endswith(".parquet")]
        if not arquivos:
            sys.exit(f"Tabela {tabela} não encontrada em gs://{BUCKET_GOLD}")
        destino.mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(arquivos):
            fs.get(f, str(destino / f"{i}.parquet"))
    return pd.concat([pd.read_parquet(f) for f in sorted(destino.glob("*.parquet"))], ignore_index=True)


def carregar_painel() -> pd.DataFrame:
    if not PAINEL.exists():
        sys.exit("Rode antes: python codigo/00_montar_painel.py")
    return pd.read_parquet(PAINEL)


def mqo(formula: str, dados: pd.DataFrame):
    """Estima por MQO (mínimos quadrados ordinários) e devolve o modelo do statsmodels."""
    return smf.ols(formula, data=dados).fit()


def tirar_medias(dados: pd.DataFrame, colunas: list, grupos: list, max_voltas: int = 100) -> pd.DataFrame:
    """Parcializa (FWL, cap. 3) as colunas contra um conjunto de dummies de grupo, sem criar as dummies.

    Com um grupo só (ex.: a votação), tirar a média do grupo É regredir na dummy do grupo e ficar com o
    resíduo. Com dois grupos (votação e deputado), tira-se a média de um, depois do outro, e repete-se até
    nada mudar: o resultado é o resíduo da regressão nas duas famílias de dummies ao mesmo tempo."""
    X = dados[colunas].astype(float).copy()
    for _ in range(max_voltas):
        antes = X.copy()
        for g in grupos:
            X = X - X.groupby(dados[g].values).transform("mean")
        if (X - antes).abs().to_numpy().max() < 1e-10:
            break
    return X


def mqo_sem_constante(y: str, xs: list, residuos: pd.DataFrame) -> dict:
    """MQO de resíduos em resíduos (a constante já saiu junto com as médias). Devolve {x: coeficiente}."""
    X = residuos[xs].to_numpy()
    b = np.linalg.lstsq(X, residuos[y].to_numpy(), rcond=None)[0]
    return dict(zip(xs, b))


def br(x: float, casas: int = 3) -> str:
    """Escreve um número com vírgula decimal, como se escreve no Brasil."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/d"
    texto = f"{x:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x: float, casas: int = 1) -> str:
    """Escreve uma proporção (0,083) como porcentagem (8,3%)."""
    return br(100 * x, casas) + "%"


def pp(x: float, casas: int = 1) -> str:
    """Escreve uma diferença de proporções (0,083) em pontos percentuais (8,3 p.p.)."""
    return br(100 * x, casas) + " p.p."


def titulo(t: str) -> None:
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def leia(texto: str) -> None:
    """Imprime a interpretação de um resultado, logo abaixo dele."""
    print("  -> " + texto.replace("p.p..", "p.p."))


def tabela_coef(modelos: dict, termos: list) -> str:
    """Tabela em texto com os coeficientes de vários modelos lado a lado (sem erros-padrão:
    inferência é assunto do cap. 4)."""
    nomes = list(modelos)
    linhas = [f"{'':28s}" + "".join(f"{n:>16s}" for n in nomes)]
    for t in termos:
        cel = []
        for m in modelos.values():
            cel.append(br(m.params[t], 4) if t in m.params else "")
        linhas.append(f"{t:28s}" + "".join(f"{c:>16s}" for c in cel))
    linhas.append(f"{'R²':28s}" + "".join(f"{br(m.rsquared, 3):>16s}" for m in modelos.values()))
    linhas.append(f"{'n':28s}" + "".join(f"{int(m.nobs):>16d}" for m in modelos.values()))
    return "\n".join(linhas)
