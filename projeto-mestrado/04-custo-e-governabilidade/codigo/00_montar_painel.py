"""Passo 0: monta as duas bases usadas em todos os passos.

1. Painel deputado × mês (dados/painel_deputado_mes.parquet). Uma linha = um deputado federal num mês (e num
   governo: maio de 2016 tem Dilma e Temer). Colunas:
   - apoio: % das votações nominais de Plenário do mês (com orientação do governo) em que o deputado votou
     como o governo orientou. Vai de 0 a 100. É a nossa medida de GOVERNABILIDADE no nível do deputado.
   - apoio_div: o mesmo, só nas votações em que o partido do deputado e o governo orientaram em sentidos
     opostos (o teste mais duro de lealdade ao governo).
   - n_votos, n_div: em quantas votações cada taxa se baseia.
   - frac_base: fração das votações do mês em que o partido do deputado tinha ministério (gabinetes do Ipea,
     convenção do chamberofdeputiesBrazil). base = 1 se frac_base > 0,5.
   - partido, uf, governo, mes.

2. Custo mensal (dados/custo_mensal.parquet): os componentes do ICG da pasta 03 em logs, e o índice SEM a média
   móvel (ver o GUIA, seção 3: a média móvel centrada mistura meses futuros no mês de hoje).

Votações usadas: Plenário, voto Sim/Não/Obstrução, orientação do governo oficial ou da bancada do Governo
(fontes 1 e 2 do chamberofdeputiesBrazil). Obstrução conta como "Não".
"""
import numpy as np
import pandas as pd

import comum
from comum import br, pct

comum.usar_chamber()
from analises.comum import p1  # noqa: E402

LEGS = (53, 54, 55, 56, 57)


# ---------------------------------------------------------------- 1. votações → deputado × mês
def painel_deputado_mes():
    partes = []
    for leg in LEGS:
        v = p1.carregar_cache(leg)
        v = v[v["fonte_orient_gov"].isin(comum.ORIENTACAO_PRINCIPAL) & v["seguiu_gov"].notna()].copy()
        v["mes"] = pd.to_datetime(v["data"]).dt.to_period("M").dt.to_timestamp()
        v["seguiu_gov"] = v["seguiu_gov"].astype(float) * 100
        v["seguiu_div"] = np.where(v["divergente"], v["seguiu_gov"], np.nan)
        partes.append(v[["deputado_id", "mes", "governo", "partido", "deputado_siglaUf", "idVotacao",
                         "seguiu_gov", "seguiu_div", "na_base"]])
    v = pd.concat(partes, ignore_index=True)
    print(f"Votos individuais usados: {br(len(v), 0)} em {br(v.idVotacao.nunique(), 0)} votações nominais de "
          f"Plenário, de {v.mes.min():%m/%Y} a {v.mes.max():%m/%Y}.")
    g = v.groupby(["deputado_id", "mes", "governo"])
    d = g.agg(n_votos=("seguiu_gov", "size"), apoio=("seguiu_gov", "mean"),
              n_div=("seguiu_div", "count"), apoio_div=("seguiu_div", "mean"),
              frac_base=("na_base", "mean"),
              partido=("partido", lambda s: s.mode().iloc[0]),
              uf=("deputado_siglaUf", lambda s: s.mode().iloc[0])).reset_index()
    # votações por mês (para descrever a agenda)
    vt = v.drop_duplicates("idVotacao").groupby("mes").size().rename("votacoes_no_mes")
    d = d.merge(vt, on="mes", how="left")
    d["base"] = (d["frac_base"] > comum.LIMIAR_BASE).astype(int)
    d["ano"] = d["mes"].dt.year
    d["mes_do_ano"] = d["mes"].dt.month
    d["ano_eleicao"] = d["ano"].isin(comum.ANOS_ELEICAO).astype(int)
    return d


# ---------------------------------------------------------------- 2. custo mensal (pasta 03)
def custo_mensal():
    c = pd.read_csv(comum.ICG_CSV)
    c["mes"] = pd.to_datetime(c["data"] + "-01")
    out = pd.DataFrame({
        "mes": c["mes"], "mandato": c["mandato"],
        "ministerios": c["ministerios"].astype(float),
        "ministerios_aliados": c["ministerios_aliados"].astype(float),
        "log_gasto": np.log(c["gasto_sem_previdencia_pct_pib"]),
        "log_emendas": np.log(c["emendas"]),
        "log_emendas_disc": np.log(c["emendas_discricionarias"]),
        # versões publicadas na pasta 03 (0 a 100, COM média móvel 2x12)
        "icg_ajustado_mm": c["icg_ajustado"], "icg_coalizao_mm": c["icg_coalizao"],
    })

    def indice(cols, pesos):
        """Mesma conta da pasta 03 (z de cada componente × peso da RAP, reponderando faltantes), SEM média
        móvel e devolvida em escore z (1 unidade = 1 desvio-padrão do índice em 2007-2026)."""
        Z = out[cols].apply(comum.z)
        w = pd.Series(pesos, index=cols)
        disp = (Z.notna() * w).sum(axis=1)
        bruto = (Z.fillna(0) * w).sum(axis=1) * w.sum() / disp
        return comum.z(bruto)

    P = comum.PESOS_RAP
    out["icg_ajustado"] = indice(["ministerios", "log_gasto", "log_emendas"],
                                 [P["ministerios"], P["gasto"], P["emendas"]])
    out["icg_sem_emendas"] = indice(["ministerios", "log_gasto"], [P["ministerios"], P["gasto"]])
    out["icg_coalizao"] = indice(["ministerios_aliados", "log_gasto", "log_emendas_disc"],
                                 [P["ministerios"], P["gasto"], P["emendas"]])
    out["icg_ajustado_mm_z"] = comum.z(out["icg_ajustado_mm"])
    return out


if __name__ == "__main__":
    comum.titulo("PASSO 0: MONTAR O PAINEL DEPUTADO × MÊS E O CUSTO MENSAL")
    d = painel_deputado_mes()
    c = custo_mensal()
    d.to_parquet(comum.PAINEL, index=False)
    c.to_parquet(comum.CUSTO, index=False)

    print(f"\nPainel: {br(len(d), 0)} deputado-meses, {br(d.deputado_id.nunique(), 0)} deputados, "
          f"{d.mes.nunique()} meses com votação.")
    ok = d[d.n_votos >= comum.MIN_VOTOS_MES]
    print(f"Com pelo menos {comum.MIN_VOTOS_MES} votações no mês: {br(len(ok), 0)} deputado-meses "
          f"({pct(len(ok) / len(d))}).")
    print(f"Da base (partido com ministério): {pct(ok.base.mean())} dos deputado-meses.")
    t = ok.groupby(["governo", "base"]).agg(apoio=("apoio", "mean"), n=("apoio", "size")).unstack("base")
    t = t.reindex(comum.MANDATOS)
    print("\nApoio médio ao governo (% das votações), por governo, fora e dentro da base:")
    print(f"  {'governo':10s} {'fora da base':>14s} {'na base':>10s} {'diferença':>10s} {'deputado-meses na base':>24s}")
    for gov, r in t.iterrows():
        print(f"  {gov:10s} {br(r[('apoio', 0)], 1):>14s} {br(r[('apoio', 1)], 1):>10s} "
              f"{br(r[('apoio', 1)] - r[('apoio', 0)], 1):>10s} {int(r[('n', 1)]):>24d}")
    comum.leia("A base vota com o governo bem mais do que quem está fora dela, em todos os governos. Bolsonaro tem "
               "pouca gente 'na base' por esta régua: até 2020 quase não deu ministério a partidos (os ministros "
               "eram sem partido pela convenção do Ipea).")
    print(f"\nCusto mensal: {c.mes.min():%m/%Y} a {c.mes.max():%m/%Y}; emendas discricionárias faltam em "
          f"{int(c.log_emendas_disc.isna().sum())} meses (2014-2016).")
