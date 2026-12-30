"""Passo 2: restos a pagar (RP) pagos em cada ano, por linha do orçamento.

RP é o que foi empenhado num ano e só pago em outro. Quase toda emenda é paga assim, então sem os RP o pagamento
parece perto de zero. O ano em que cada base guarda os RP foi conferido na pasta 03 (00c_cobertura_restos_a_pagar.py).
Faltam os RP pagos em 2004 e em 2021 (não há base de dezembro de 2003 nem de 2021).
Saída: dados/rp_pagos.parquet (ano do pagamento, linha, valor).
"""
import importlib
import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from comum import DADOS, PASTA

COD03 = PASTA.parent / "03-indice-custo-governo" / "codigo"


def um(par):
    ano, base = par
    sys.path.insert(0, str(COD03))
    sys.modules.pop("comum", None)
    spec = importlib.util.spec_from_file_location("c00", COD03 / "00c_cobertura_restos_a_pagar.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    r = m.rp_pagos(base, ano).rename("rp").reset_index()
    r.insert(0, "ano_pag", ano)
    return r


if __name__ == "__main__":
    pares = {2003: 2002, 2005: 2004, 2006: 2005, 2007: 2006, 2008: 2007, 2009: 2008, 2010: 2009, 2011: 2010, 2012: 2011}
    pares.update({a: a for a in range(2013, 2021)})
    with ProcessPoolExecutor(4) as pool:
        d = pd.concat(pool.map(um, pares.items()), ignore_index=True)
    d = d[d.rp > 0]
    d.to_parquet(DADOS / "rp_pagos.parquet", index=False)
    print((d.groupby("ano_pag").rp.sum() / 1e9).round(1).to_dict())
