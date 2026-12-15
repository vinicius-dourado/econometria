"""Passo 2: o painel deputado × mês com efeitos fixos (resultado principal).

Pergunta: num mês em que o governo está mais caro, os deputados da base votam mais com ele?

Modelo (para cada deputado i da base, no mês t, no governo g):

    apoio_it = b · ICG_t + a_(i,g) + m_(mês do ano) + c · ano_eleição_t + erro_it

- a_(i,g): efeito fixo de deputado DENTRO de cada governo. Compara o deputado com ele mesmo, no mesmo governo.
  Tira tudo o que é fixo no deputado (ideologia, partido, região) e no governo (presidente, agenda, tamanho
  da coalizão), inclusive a diferença de patamar entre governos que o passo 1 mostrou;
- m: efeito fixo do mês do ano (janeiro, fevereiro...): o gasto tem sazonalidade forte (dezembro);
- ano_eleição: em anos de eleição o Congresso vota menos e o pagamento de emendas se concentra antes de julho.

O ICG varia só no tempo (é o mesmo para todos os deputados no mês). Por isso os erros-padrão são agrupados
por deputado E por mês: os 300 deputados da base num mês não são 300 observações independentes sobre o ICG.

Saídas: resultados/tab2_painel.md
"""
import warnings

import pandas as pd
import pyfixest as pf

import comum
from comum import br, coef, feols, leia, titulo

b = comum.base_analise(so_base=True)
print(f"Amostra: {br(len(b), 0)} deputado-meses da base, {br(b.deputado_id.nunique(), 0)} deputados, "
      f"{b.mes.nunique()} meses. Apoio médio: {br(b.apoio.mean(), 1)}% (DP {br(b.apoio.std(), 1)}).")

# ------------------------------------------------------------------ 1. a escada de especificações
titulo("1. A ESCADA: DO MQO EMPILHADO AO EFEITO FIXO DE DEPUTADO × GOVERNO (ICG ajustado, em DP)")
ESCADA = {
    "(1) MQO empilhado": "apoio ~ icg_ajustado",
    "(2) + EF deputado": "apoio ~ icg_ajustado | deputado_id",
    "(3) + EF governo e mês do ano": "apoio ~ icg_ajustado + ano_eleicao | deputado_id + governo + mes_do_ano",
    "(4) EF deputado × governo": "apoio ~ icg_ajustado + ano_eleicao | deputado_id^governo + mes_do_ano",
}
esc = {k: coef(feols(f, b), "icg_ajustado") for k, f in ESCADA.items()}
for k, r in esc.items():
    print(comum.linha_coef(k, *r[:3]))
leia(f"Empilhando tudo (1), 1 desvio-padrão a mais de ICG vem com {br(esc['(1) MQO empilhado'][0], 1)} p.p. de apoio. "
     "É a comparação entre governos do passo 1 de novo: governos caros com base menos fiel.")
leia(f"Comparando cada deputado consigo mesmo no mesmo governo (4), sobra {br(esc['(4) EF deputado × governo'][0], 1)} "
     f"p.p., com IC de 95% de {br(esc['(4) EF deputado × governo'][0] - 1.96 * esc['(4) EF deputado × governo'][1], 1)} a "
     f"{br(esc['(4) EF deputado × governo'][0] + 1.96 * esc['(4) EF deputado × governo'][1], 1)}. Não dá para "
     "distinguir de zero. Mas o intervalo também diz algo útil: ele EXCLUI que um mês 1 DP mais caro venha com a "
     f"base votando mais de {br(esc['(4) EF deputado × governo'][0] + 1.96 * esc['(4) EF deputado × governo'][1], 1)} "
     "p.p. a mais com o governo. Para ter escala, o apoio de um deputado-mês para outro varia com DP de "
     f"{br(b.apoio.std(), 0)} p.p.")

# ------------------------------------------------------------------ 2. erros-padrão
titulo("2. O MESMO COEFICIENTE, CINCO ERROS-PADRÃO (especificação 4)")
f4 = ESCADA["(4) EF deputado × governo"]
eps = {}
ep = {"homocedástico (iid)": "iid", "robusto (HC1)": "hetero", "agrupado por deputado": {"CRV1": "deputado_id"},
      "agrupado por mês": {"CRV1": "mes"}, "agrupado por deputado e mês": comum.DOIS_SENTIDOS}
for nome, v in ep.items():
    r = coef(feols(f4, b, vcov=v), "icg_ajustado")
    eps[nome] = r[1]
    print(f"  {nome:30s} EP = {br(r[1], 2):>5s}   p = {br(r[2], 3)}")
leia(f"O ICG é um número por mês. Tratar os ~34 mil deputado-meses como independentes (iid, HC1, ou agrupar só "
     f"por deputado) finge que temos 34 mil 'sorteios' do custo, quando temos {b.mes.nunique()} meses. Agrupar por "
     f"mês reconhece isso, e o erro-padrão fica {br(eps['agrupado por deputado e mês'] / eps['agrupado por deputado'], 0)} "
     "vezes maior: o coeficiente que parecia 'altamente significativo' deixa de ser. É a mesma lição do cap. 4 / pasta 02 (erros "
     "agrupados): quem decide o agrupamento é o nível em que a variável explicativa varia.")

# ------------------------------------------------------------------ 3. versões do índice e robustez
titulo("3. VERSÕES DO ÍNDICE E ROBUSTEZ (especificação 4)")
linhas = []
VERSOES = {"icg_ajustado": "ICG ajustado", "icg_sem_emendas": "ICG ajustado sem emendas",
           "icg_coalizao": "ICG de coalizão", "icg_ajustado_mm_z": "ICG ajustado COM média móvel"}
for x, nome in VERSOES.items():
    r = coef(feols(f4.replace("icg_ajustado", x), b), x)
    print(comum.linha_coef(nome, *r[:3]))
    linhas.append((nome, "apoio (todas as votações)", *r))
leia("Nenhuma versão do índice construída mês a mês tem relação clara com o apoio da base dentro do governo. A "
     "versão de coalizão (a que mais interessa à pergunta: ministérios de aliados e emendas que o governo ainda "
     "escolhe) fica praticamente em zero.")
mm = coef(feols(f4.replace("icg_ajustado", "icg_ajustado_mm_z"), b), "icg_ajustado_mm_z")
leia(f"A série COM média móvel dá {br(mm[0], 1)} p.p. e 'significativa'. Não use: a média móvel centrada põe no "
     "mês de hoje o custo dos 6 meses seguintes, e o resultado pode estar dizendo que o governo PASSA A GASTAR "
     "MAIS DEPOIS de meses de apoio fraco (ver passo 4).")

print()
bd = b[b.n_div >= 3]
r = coef(feols(f4.replace("apoio ~", "apoio_div ~"), bd), "icg_ajustado")
print(comum.linha_coef("Só votações partido × governo", *r[:3]))
linhas.append(("ICG ajustado", "apoio quando partido e governo divergem", *r))
leia(f"Nas votações em que o partido do deputado orientou contra o governo ({br(r[3], 0)} deputado-meses com "
     "pelo menos 3 delas), o teste mais duro de fidelidade ao governo, o coeficiente é praticamente zero e o "
     "intervalo é estreito (cerca de ±1,5 p.p.).")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    mp = pf.feols(f4, data=b, vcov=comum.DOIS_SENTIDOS, weights="n_votos")
r = coef(mp, "icg_ajustado")
print(comum.linha_coef("Ponderado pelo nº de votações", *r[:3]))
linhas.append(("ICG ajustado", "apoio, ponderado pelo nº de votações", *r))
leia(f"Dando mais peso aos deputado-meses com mais votações (taxas mais precisas), o coeficiente fica "
     f"{br(r[0], 1)} p.p. (p = {br(r[2], 2)}): mais negativo, nunca positivo. A conclusão não muda: custo maior "
     "no mês não vem com base mais fiel.")

t = pd.DataFrame(linhas, columns=["índice", "variável dependente", "coef", "EP", "p", "n"])
t["IC 95%"] = [f"{br(c - 1.96 * e, 1)} a {br(c + 1.96 * e, 1)}" for c, e in zip(t.coef, t.EP)]
t["coef (p.p. por DP)"] = t.coef.map(lambda x: br(x, 2))
t["EP"] = t.EP.map(lambda x: br(x, 2))
t["p"] = t.p.map(lambda x: br(x, 3))
t = t[["índice", "variável dependente", "coef (p.p. por DP)", "EP", "IC 95%", "p", "n"]].set_index("índice")
esc_t = pd.DataFrame([(k, br(r[0], 2), br(r[1], 2), br(r[2], 3), r[3]) for k, r in esc.items()],
                     columns=["especificação", "coef (p.p. por DP)", "EP", "p", "n"]).set_index("especificação")
(comum.RESULTADOS / "tab2_painel.md").write_text(
    "# Apoio da base ao governo e custo de governo: painel deputado × mês\n\n"
    "Variável dependente: % das votações nominais de Plenário do mês em que o deputado da base votou como o "
    "governo orientou. Coeficiente: variação em pontos percentuais para 1 desvio-padrão a mais do índice "
    "(sem média móvel, salvo indicação). Erros-padrão agrupados por deputado e por mês.\n\n"
    "## Escada de especificações (ICG ajustado)\n\n" + comum.tabela_md(esc_t) +
    "\n\n## Versões e robustez (EF deputado × governo, mês do ano, ano de eleição)\n\n" + comum.tabela_md(t) + "\n")
print("\nTabela: resultados/tab2_painel.md")
