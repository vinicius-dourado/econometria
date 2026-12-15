"""Experimento 9: que comparações os nossos dados permitem? (números usados no METODOS.md)

- 9.1 Quando a impositividade começou: a LDO 2014 (Lei 12.919, de 24/12/2013, art. 52) já tornou obrigatória a
  execução das emendas individuais no exercício de 2014; a EC 86 (17/3/2015) só a levou para a Constituição.
  O que muda no Experimento 1 se o corte for 2014 e não 2015?
- 9.2 Uma comparação dentro do mesmo governo e da mesma legislatura (Dilma 1: 2011-2013 × 2014), com o ciclo
  anterior (Lula 2: 2007-2009 × 2010) como controle do ano eleitoral: diferenças em diferenças entre ciclos.
- 9.3 Dilma 2 × Temer: mesma legislatura, mesma regra, outro governo. Quem está nos dois períodos, e que dados
  de pagamento existem para cada um.
"""
import numpy as np
import pandas as pd

import comum
from comum import br, leia, pp, titulo


def main():
    d = comum.carregar_painel()
    d = d[d["n_votos"] >= comum.MIN_VOTOS_ANO].copy()

    titulo("9.1 O corte da regra: 2014 (LDO 2014) ou 2015 (EC 86)?")
    a = d[d["ano"].between(2007, 2026)].copy()
    a["pos2014"] = (a["ano"] >= 2014).astype(int)
    a["pos2015"] = (a["ano"] >= 2015).astype(int)
    g = comum.codigos(a["deputado_id"])
    for nome, f, amostra in (("corte em 2015 (Exp. 1)", "apoio_gov ~ pos2015 + na_base", a),
                             ("corte em 2014 (LDO 2014)", "apoio_gov ~ pos2014 + na_base", a),
                             ("sem 2013-2015 (transição)", "apoio_gov ~ pos2015 + na_base", a[~a["ano"].between(2013, 2015)])):
        m = comum.mqo(f, amostra, cov="cluster", grupos=comum.codigos(amostra["deputado_id"]))
        t = f.split("~")[1].split("+")[0].strip()
        print(f"{nome:28s} " + comum.linha(m, t, t)[27:] + f"   n = {int(m.nobs)}")
    del g
    leia("Com o corte em 2014, o ano de 2014 (já impositivo pela LDO) sai do 'antes', e o sinal se inverte: o "
         "'aumento' de 1,2 p.p. do Experimento 1 dependia de contar 2014, ano de queda do apoio a Dilma, como "
         "'antes'. Sem a transição, o efeito some. O resultado não é robusto à data da regra.")
    leia("E o problema de fundo continua: a dummy de período é colinear com a troca de governo e de legislatura.")
    leia("2013 também é suspeito: a PEC do orçamento impositivo tramitou na Câmara em 2013, e os deputados podiam "
         "antecipar a regra (efeito antecipação). Por isso a versão 'sem 2013-2015' tira a transição inteira.")

    titulo("9.2 Diferenças em diferenças entre ciclos: Dilma 1 (2014 × 2011-13) contra Lula 2 (2010 × 2007-09)")
    c = d[d["ano"].between(2007, 2014)].copy()
    c["leg54"] = (c["ano"] >= 2011).astype(int)
    c["ultimo"] = c["ano"].isin([2010, 2014]).astype(int)
    c["ultimo_x_leg54"] = c["ultimo"] * c["leg54"]
    med = c.groupby(["leg54", "ultimo"])["apoio_gov"].mean().unstack()
    print("Apoio médio:  (linhas: 0 = Lula 2, 1 = Dilma 1; colunas: 0 = três primeiros anos, 1 = ano eleitoral)")
    print(med.round(3).to_string())
    dd = (med.loc[1, 1] - med.loc[1, 0]) - (med.loc[0, 1] - med.loc[0, 0])
    print(f"diferença em diferenças das médias = ({br(med.loc[1, 1])} - {br(med.loc[1, 0])}) - ({br(med.loc[0, 1])} - "
          f"{br(med.loc[0, 0])}) = {br(dd, 4)}")
    m = comum.mqo("apoio_gov ~ leg54 + ultimo + ultimo_x_leg54 + na_base", c, cov="cluster",
                  grupos=comum.codigos(c["deputado_id"]))
    print(comum.linha(m, "ultimo_x_leg54", "DiD, com na_base"))
    xs = ["ultimo", "ultimo_x_leg54", "na_base", "leg54"]
    res = comum.tirar_medias(c, ["apoio_gov"] + xs, ["deputado_id"])
    xs = [x for x in xs if res[x].abs().sum() > 1e-8]
    mfe = comum.mqo_residuos(res, "apoio_gov", xs, cov="cluster", grupos=comum.codigos(c["deputado_id"]))
    print(comum.linha(mfe, "ultimo_x_leg54", "DiD, efeito fixo de deputado"))
    leia("A ideia: 2014 foi o primeiro ano impositivo E um ano eleitoral. Para não confundir as duas coisas, compara-se "
         "a mudança do apoio no ano eleitoral de 2014 com a do ano eleitoral anterior (2010), quando não havia "
         "impositividade. O que sobra é o efeito da regra, se o resto do ciclo se repetisse.")
    leia(f"A diferença em diferenças é de {pp(m.params['ultimo_x_leg54'])}, com t de "
         f"{br(m.tvalues['ultimo_x_leg54'], 0)} agrupando por deputado. Esse t é uma ilusão: o 'tratamento' (2014) é "
         "um choque comum a todos os deputados naquele ano. Há UM ano tratado; agrupar por deputado não leva isso em "
         "conta. A pergunta certa é: uma diferença desse tamanho seria rara entre anos sem mudança de regra?")
    ym = c.groupby("ano")["apoio_gov"].mean()
    print("\nPlacebos: a mesma conta para cada posição do ciclo (ano k do ciclo contra a média dos outros três)")
    for k in range(4):
        a54, a53 = 2011 + k, 2007 + k
        o54 = ym.loc[[x for x in range(2011, 2015) if x != a54]].mean()
        o53 = ym.loc[[x for x in range(2007, 2011) if x != a53]].mean()
        print(f"  ano {k + 1} do ciclo ({a53} e {a54}): DiD = {pp((ym[a54] - o54) - (ym[a53] - o53))}")
    leia("O ano 4 (2014) é o mais negativo, mas o ano 1 se move quase o mesmo tanto, para cima: o apoio médio oscila "
         "muito de um ano para o outro (lua de mel do governo novo, crises). Com 4 posições de ciclo, o menor valor-p possível numa inferência por permutação é "
         "1/4 = 0,25. Este desenho não tem como distinguir a regra de um ano ruim do governo.")
    leia("Mesmo assim, ele mostra o caminho: 2014 é o único ano com a regra nova DENTRO do mesmo governo e da mesma "
         "legislatura. Com uma dose (deputados que dependiam mais do favor do governo para executar emendas antes de "
         "2014), vira uma diferença em diferenças com variação entre deputados, e a inferência passa a ter muitos "
         "grupos. Falta o dado: a execução das emendas de 2008-2013 por deputado (SIGA).")

    titulo("9.3 Dilma 2 × Temer: mesma legislatura, mesma regra, outro governo")
    t = d[d["ano"].between(2015, 2018)].copy()
    t["periodo"] = np.where(t["governo"].eq("Dilma 2"), "Dilma 2", "Temer")
    por = t.groupby(["deputado_id", "periodo"]).apply(
        lambda x: np.average(x["apoio_gov"], weights=x["n_votos"]), include_groups=False).unstack()
    ambos = por.dropna()
    part = t.drop_duplicates("deputado_id", keep="first").set_index("deputado_id")["partido"]
    esquerda = {"PT", "PCdoB", "PSOL", "PDT", "REDE", "PSB"}
    ambos = ambos.join(part)
    ambos["grupo"] = np.where(ambos["partido"].isin(esquerda), "esquerda (PT e aliados)", "demais")
    print(f"Deputados com 20+ votações nos dois períodos: {len(ambos)} (de {t['deputado_id'].nunique()} na 55ª legislatura)")
    print(ambos.groupby("grupo")[["Dilma 2", "Temer"]].agg(["mean", "count"]).round(3).to_string())
    leia("Apoio ao governo de cada período, nas votações que cada governo orientou. Os níveis não se comparam "
         "diretamente: a pauta mudou (o 'governo' do Temer pediu outras coisas). O que se compara é QUEM mudou: os "
         "mesmos deputados, com a mesma regra de emendas, trocaram de lado quando trocou o governo.")
    p2 = pd.read_parquet(comum.PAGAMENTOS)
    janelas = {"Dilma 2 (jan./2015 a 11/5/2016)": ("2015-01-01", "2016-05-11"),
               "Temer (12/5/2016 a dez./2018)": ("2016-05-12", "2018-12-31")}
    for nome, (ini, fim) in janelas.items():
        q = p2[p2["dt"].between(ini, fim)]
        print(f"{nome:32s} pago com data no gold: R$ {br(q['pago_mi'].sum(), 0)} mi em {q['dt'].nunique()} dias")
    leia("Para o Dilma 2 quase não há pagamento datado no gold: as emendas de 2015 foram pagas sobretudo em 2016, e "
         "os restos a pagar de 2014 e antes não têm valor no gold. Comparar o 'quando' entre Dilma 2 e Temer exige "
         "antes buscar as ordens bancárias de 2015 no Portal da Transparência.")


if __name__ == "__main__":
    main()
