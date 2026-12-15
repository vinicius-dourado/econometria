"""Experimento 8: os números de viabilidade usados no DESENHO.md.

Não ensina nada novo do cap. 4. Responde a perguntas práticas sobre o desenho da pesquisa:
- a suspensão do STF em 2024 é um evento limpo para o pagamento, ou se confunde com a vedação eleitoral?
- dá para separar a parte da fila que depende da prefeitura da parte que depende do governo federal?
- há municípios que recebem emendas de vários autores no mesmo ano (para comparar autores no mesmo lugar)?
- quantos grupos há para agrupar o erro-padrão (partidos, votações-chave)?
"""
import duckdb
import pandas as pd

import comum
from comum import br, leia, titulo


def fato_parte():
    """Caminho dos arquivos do fato_parte no cache do gold (baixa, se faltar)."""
    pasta = comum.GOLD_LOCAL / "emendas" / "fato_parte"
    if not any(pasta.glob("*.parquet")):
        comum.gold("emendas/fato_parte")
    return f"'{pasta.as_posix()}/*.parquet'"


def main():
    titulo("8.1 O pagamento das emendas individuais em 2024: vedação eleitoral × suspensão do STF")
    p2 = pd.read_parquet(comum.PAGAMENTOS)
    cortes = pd.to_datetime(["2024-01-01", "2024-07-06", "2024-08-14", "2024-10-06", "2024-10-27", "2024-12-02", "2025-01-01"])
    nomes = ["1/jan a 5/jul (antes da vedação)", "6/jul a 13/ago (vedação)", "14/ago a 5/out (vedação + STF)",
             "6/out a 26/out (STF; 2º turno em alguns municípios)", "27/out a 1/dez (só STF)", "2/dez a 31/dez (liberado)"]
    q = p2[(p2["dt"] >= cortes[0]) & (p2["dt"] < cortes[-1])].copy()
    q["janela"] = pd.cut(q["dt"], cortes, right=False, labels=nomes)
    t = q.pivot_table(index="janela", columns="caminho", values="pago_mi", aggfunc="sum", observed=False).fillna(0.0)
    t["total"] = t.sum(axis=1)
    dias = pd.Series([(b - a).days for a, b in zip(cortes[:-1], cortes[1:])], index=nomes)
    t["por_dia"] = t["total"] / dias.values
    print(t.round(0).to_string())
    leia("R$ milhões pagos da cota individual em cada janela de 2024. A vedação eleitoral (Lei 9.504/1997, art. 73, "
         "VI, a: três meses antes da eleição municipal de 6/10) já tinha parado os pagamentos em 6 de julho. A "
         "suspensão do STF (14/8) caiu em cima da vedação.")
    leia("Só de 27 de outubro (depois do 2º turno) a 1º de dezembro a suspensão do STF é a ÚNICA razão para não "
         "pagar: são 5 semanas. É uma janela curta, e logo antes do pico de dezembro. Para o pagamento, a suspensão "
         "não é o 'evento limpo' que o desenho 4-c.1 supunha.")

    fp = fato_parte()
    con = duckdb.connect()
    titulo("8.2 As duas metades da fila do Pix: até aprovar o plano de trabalho, e da aprovação ao pagamento")
    r = con.sql(f"""
        select ano, count(*) as partes_pagas,
               avg((dt_pt_aprovacao is not null)::int) as com_data_pt,
               median(date_diff('day', dt_indicacao, dt_pt_aprovacao)) as dias_ind_pt,
               median(date_diff('day', dt_pt_aprovacao, dt_primeiro_pagamento)) as dias_pt_pag,
               avg((dt_pt_aprovacao <= dt_primeiro_pagamento)::int) filter (where dt_pt_aprovacao is not null) as pt_antes_pag
        from {fp}
        where rp = 6 and tipo_parte = 'plano_acao' and dt_primeiro_pagamento is not null
        group by ano order by ano""").df().set_index("ano")
    print(r.round(3).to_string())
    leia("Partes de transferências especiais (Pix) pagas, por exercício. dias_ind_pt = mediana de dias entre a "
         "indicação e a aprovação do plano de trabalho; dias_pt_pag = mediana entre a aprovação e o 1º pagamento.")
    leia("Até 2024 o plano de trabalho era quase sempre aprovado DEPOIS do pagamento (mediana negativa). Desde 2025 "
         "(regras da ADPF 854 e da LC 210/2024) ele tem de vir antes, e a data existe para quase todas as partes. "
         "Isso divide a fila em duas: o tempo até a aprovação mistura a prefeitura (que cadastra o plano) e o ministério "
         "(que o analisa); o tempo da aprovação ao pagamento é só do governo federal. É a medida mais limpa do "
         "'quando' como moeda.")

    titulo("8.3 Municípios que recebem de vários autores no mesmo ano")
    m = con.sql(f"""
        with x as (
            select ano, municipio_ibge, regime = 'fundo_a_fundo' as ff, tipo_parte = 'plano_acao' as pix,
                   count(distinct autor_cod) over (partition by ano, municipio_ibge, regime = 'fundo_a_fundo',
                                                   tipo_parte = 'plano_acao') as autores
            from {fp}
            where rp = 6 and municipio_ibge is not null
              and coalesce(dt_primeiro_pagamento, dt_deposito) is not null
              and (regime = 'fundo_a_fundo' or tipo_parte = 'plano_acao'))
        select ano,
               avg((autores >= 2)::int) filter (where pix) as pix_2_autores,
               avg((autores >= 2)::int) filter (where ff) as ff_2_autores
        from x where ano >= 2020 group by ano order by ano""").df().set_index("ano")
    print(m.round(3).to_string())
    leia("Fração das partes pagas que estão num município × ano com dois ou mais autores, no Pix e na saúde fundo a "
         "fundo. Desde 2022, mais de 3/4 das partes do Pix e mais de 90% das da saúde estão nessa situação.")
    leia("Isso permite comparar partes de autores diferentes NO MESMO município e ano (efeitos fixos de município × "
         "ano): a capacidade da prefeitura, que é a principal variável omitida do Experimento 5, sai da conta.")

    titulo("8.4 Quantos grupos há para agrupar o erro-padrão")
    e6 = comum.script_01("06_pagamento_e_voto.py")
    v = e6.votos()
    g = v.groupby("governo").agg(votacoes=("idVotacao", "nunique"), deputados=("deputado_id", "nunique"),
                                 partidos=("partido", "nunique"))
    g["votacoes_chave"] = v[v["chave"].eq(1)].groupby("governo")["idVotacao"].nunique()
    print(g.loc[[x for x in ("Temer", "Bolsonaro", "Lula 3") if x in g.index]].to_string())
    leia("Deputados e votações são centenas ou milhares: agrupar por eles é seguro. Partidos são 26 a 35 (muitos com 1 ou 2 "
         "deputados), e votações-chave por governo, poucas dezenas: com menos de uns 40 grupos, o erro-padrão agrupado tende a ficar "
         "pequeno demais. Nos desenhos no nível do partido ou só com votações-chave, usar o wild cluster bootstrap.")
    leia(f"Para comparação: no Experimento 6, o efeito mínimo detectável do pago antes do voto (deputado × votação) "
         f"é de uns 2,8 × 0,00073 = {br(2.8 * 0.00073, 4)} por R$ 1 milhão, ou 0,2 p.p.")


if __name__ == "__main__":
    main()
