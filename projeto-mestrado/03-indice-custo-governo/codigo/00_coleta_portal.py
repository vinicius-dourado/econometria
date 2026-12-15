"""Passo 0 (opcional): baixa do Portal da Transparência a despesa mensal por órgão superior e grava
insumos/portal_despesa_orgao_mensal.csv (já versionado; só rode para atualizar).

Usa a mesma consulta da página "Execução da Despesa por Órgão" (portaldatransparencia.gov.br/despesas/orgao),
uma requisição por ano, com 8 segundos entre elas. O Portal reclassifica a despesa antiga pela estrutura atual
de órgãos (a Previdência de 2014 aparece no órgão 33000, por exemplo), o que deixa a série comparável no tempo.

Se o Portal responder com a página "Human Verification" (código 405), abra a consulta no navegador, passe pela
verificação e rode de novo. A série desta pasta foi coletada assim em 15/12/2026, pelo navegador.
"""
import sys
import time
from collections import defaultdict
from pathlib import Path

import requests

INSUMOS = Path(__file__).resolve().parent.parent / "insumos"
URL = ("https://portaldatransparencia.gov.br/despesas/orgao/resultado?paginacaoSimples=true&tamanhoPagina=500"
       "&offset=0&direcaoOrdenacao=asc&colunaOrdenacao=orgaoSuperior&de=01%2F01%2F{a}&ate=31%2F12%2F{a}"
       "&colunasSelecionadas=mesAno%2CorgaoSuperior%2CvalorDespesaLiquidada%2CvalorDespesaPaga")
FAZENDA, PREVIDENCIA = "25000", "33000"


def numero(s):
    """'1.234,56' -> 1234.56 (aceita sinal negativo)."""
    if s is None:
        return 0.0
    s = str(s).strip()
    neg = s.startswith("-") or s.startswith("(")
    v = float("".join(ch for ch in s if ch.isdigit() or ch == ",").replace(",", ".") or 0)
    return -v if neg else v


def main(ano_ini=2014, ano_fim=2026):
    linhas = []
    for a in range(ano_ini, ano_fim + 1):
        r = requests.get(URL.format(a=a), headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        if r.status_code != 200:
            sys.exit(f"{a}: o Portal respondeu {r.status_code}. Passe pela verificação no navegador e tente de novo.")
        dados = r.json()["data"]
        mes = defaultdict(lambda: [0.0] * 6 + [0])
        for d in dados:
            m = mes[d["mesAno"]]
            liq, pago = numero(d["valorDespesaLiquidada"]), numero(d["valorDespesaPaga"])
            cod = d["orgaoSuperior"][:5]
            m[0] += liq; m[3] += pago; m[6] += 1
            if cod == FAZENDA:
                m[1] += liq; m[4] += pago
            if cod == PREVIDENCIA:
                m[2] += liq; m[5] += pago
        for k, m in mes.items():
            mm, aa = k.split("/")
            linhas.append([int(aa), int(mm)] + [round(x / 1e6, 1) for x in m[:6]] + [m[6]])
        print(a, len(dados), "linhas")
        time.sleep(8)
    linhas.sort()
    with open(INSUMOS / "portal_despesa_orgao_mensal.csv", "w") as f:
        f.write("ano,mes,liquidado_total_mi,liquidado_fazenda_mi,liquidado_previdencia_mi,pago_total_mi,"
                "pago_fazenda_mi,pago_previdencia_mi,n_orgaos_superiores\n")
        for l in linhas:
            f.write(",".join(str(x) for x in l) + "\n")


if __name__ == "__main__":
    main()
