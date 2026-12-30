"""Passo 0: votos nominais de Plenário de 2001 a 2006, com a orientação do governo.

Fonte: serviço SitCamaraWS da Câmara (www.camara.leg.br). De 2007 em diante os votos vêm do
chamberofdeputiesBrazil (ver 01_montar_painel.py). Cada proposição é baixada uma vez e fica em dados/ws/.
Saída: insumos/apoio_deputado_ano_2001_2006.csv, uma linha por deputado e ano, com o número de
votações orientadas pelo governo em que ele votou e em quantas votou como o governo pediu.
"""
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from comum import DADOS, INSUMOS

WS = "https://www.camara.leg.br/SitCamaraWS/Proposicoes.asmx"
PASTA = DADOS / "ws"


def baixar(url, destino):
    if destino.exists():
        return destino.read_bytes()
    for espera in (2, 4, 8, 16, None):
        try:
            b = urllib.request.urlopen(url, timeout=90).read()
            ET.fromstring(b)
            destino.write_bytes(b)
            return b
        except urllib.error.HTTPError as e:
            if e.code in (400, 404, 500):
                return None
        except Exception:
            pass
        if espera:
            time.sleep(espera)
    return None


def main():
    PASTA.mkdir(parents=True, exist_ok=True)
    alvos = set()
    for ano in range(2001, 2007):
        b = baixar(f"{WS}/ListarProposicoesVotadasEmPlenario?ano={ano}&tipo=", PASTA / f"lista_{ano}.xml")
        for p in ET.fromstring(b).iter("proposicao"):
            # "MSC 199/2003 => PL ..." : fica a sigla/número/ano do começo
            m = re.match(r"\s*(\w+)\s+(\d+)/(\d{4})", p.findtext("nomeProposicao") or "")
            if m:
                alvos.add(m.groups())

    def um(t):
        q = urllib.parse.urlencode({"tipo": t[0], "numero": t[1], "ano": t[2]})
        return t, baixar(f"{WS}/ObterVotacaoProposicao?{q}", PASTA / f"{t[0]}_{t[1]}_{t[2]}.xml")

    with ThreadPoolExecutor(5) as ex:
        baixados = list(ex.map(um, sorted(alvos)))
    falhas = [t for t, b in baixados if b is None]
    print(f"proposições: {len(alvos)}; sem resposta: {len(falhas)} {falhas[:8]}")

    votos, vistas, sem_gov = [], set(), 0
    for t, b in baixados:
        if b is None:
            continue
        for v in ET.fromstring(b).iter("Votacao"):
            ano = int(v.get("Data").split("/")[2])
            chave = (v.get("Data"), v.get("Hora"), v.get("ObjVotacao"), v.get("Resumo"))
            if chave in vistas or not 2001 <= ano <= 2006:
                continue
            vistas.add(chave)
            gov = [o.get("orientacao").strip() for o in v.iter("bancada") if o.get("Sigla").upper().startswith("GOV")]
            if not gov or gov[0] not in ("Sim", "Não", "Obstrução"):
                sem_gov += 1
                gov = [None]
            for d in v.iter("Deputado"):
                votos.append((ano, d.get("ideCadastro"), d.get("Nome").strip(), d.get("Partido").strip(),
                              d.get("UF").strip(), d.get("Voto").strip(), gov[0], len(vistas)))
    d = pd.DataFrame(votos, columns=["ano", "deputado_id", "nome", "partido", "uf", "voto", "gov", "vot"])
    print("votações:", d.groupby("ano").vot.nunique().to_dict(), "| sem orientação do governo:", sem_gov)
    # obstrução conta como "Não", como nas pastas 01 e 04
    dirs = {"Sim": 1, "Não": 0, "Obstrução": 0}
    d["dv"], d["dg"] = d.voto.map(dirs), d.gov.map(dirs)
    d["ok"] = d.dv.notna() & d.dg.notna()
    d["com_gov"] = d.ok & (d.dv == d.dg)
    g = d.groupby(["ano", "deputado_id"]).agg(
        nome=("nome", "last"), uf=("uf", "last"), partido=("partido", lambda s: s.mode().iloc[0]),
        n_votos=("ok", "sum"), n_com_governo=("com_gov", "sum")).reset_index()
    g.to_csv(INSUMOS / "apoio_deputado_ano_2001_2006.csv", index=False)
    print(g.groupby("ano").agg(deputados=("nome", "size"), votos=("n_votos", "median"),
                               apoio=("n_com_governo", "sum"), tot=("n_votos", "sum")).assign(apoio=lambda x: x.apoio / x.tot))


if __name__ == "__main__":
    main()
