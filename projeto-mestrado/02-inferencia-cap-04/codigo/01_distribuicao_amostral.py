"""Experimento 1 do cap. 4 (seção 4.1): a distribuição amostral dos estimadores de MQO.

Os testes do cap. 4 dependem de uma hipótese nova, RLM.6 (normalidade): o erro u é normal, independente
dos x, com média zero e variância constante. Com ela, (b^ - b)/ep(b^) segue uma t de Student com n - k - 1
graus de liberdade. Aqui olhamos (1) se os resíduos do nosso modelo parecem normais e (2) como é, de fato,
a distribuição de b^ e de t quando sabemos que o b verdadeiro é zero, embaralhando o x.

Modelo: o da Lição 2.3 da pasta 01, apoio_gov = b0 + b1·frac_paga + b2·na_base + b3·lider + b4·pres_comissao
+ dummies de ano + u, com 5.569 deputado × ano.
"""
import matplotlib.pyplot as plt
import numpy as np
import patsy
from scipy import stats

import comum
from comum import br, leia, pct, titulo

REPETICOES = 2000
SEMENTE = 2026


def main():
    d = comum.painel_exp2()
    m = comum.mqo(comum.F_EXP2, d)
    n, k = int(m.nobs), int(m.df_model)
    gl = int(m.df_resid)

    titulo("1.1 Os resíduos parecem normais? (hipótese RLM.6)")
    u = m.resid
    s = np.sqrt(m.scale)
    fora = (np.abs(u) > 2 * s).mean()
    print(f"n = {n}, k = {k} regressores (com as dummies de ano), gl = n - k - 1 = {gl}")
    print(f"sigma^ (erro-padrão da regressão) = {br(s, 4)}")
    print(f"assimetria dos resíduos = {br(stats.skew(u), 2)}   (normal: 0)")
    print(f"curtose dos resíduos    = {br(stats.kurtosis(u, fisher=False), 2)}   (normal: 3)")
    print(f"resíduos a mais de 2 sigma^ da média: {pct(fora)}   (normal: 4,6%)")
    leia(f"sigma^ = {br(s, 3)}: o apoio de um deputado típico fica uns {br(100 * s, 0)} pontos percentuais acima ou abaixo "
         "do que o modelo prevê.")
    leia("Assimetria negativa: a cauda esquerda é longa. São os deputados que votam muito menos com o governo do que "
         "base, cargos e pagamento preveem (a oposição de partidos sem ministério, por exemplo). A curtose e a fração "
         "de resíduos grandes ficam perto das da normal: o desvio está na forma (torta), não no peso das caudas.")
    leia("RLM.6 não vale aqui, e nem poderia: apoio_gov vai de 0 a 1, e uma variável limitada não tem erro normal. "
         "O cap. 5 mostra que, com n grande, a estatística t fica perto da t de Student mesmo sem normalidade. "
         "Com 5.569 observações, isso é o que nos salva. Com n = 12 (Experimento 4 da pasta 01), não salvaria.")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(u, bins=60, density=True, color="#9db4d6", label="resíduos")
    x = np.linspace(u.min(), u.max(), 300)
    ax.plot(x, stats.norm.pdf(x, 0, s), color="#c44e52", lw=2, label="normal com a mesma variância")
    ax.set_xlabel("resíduo (apoio observado - apoio previsto)")
    ax.legend(frameon=False)
    ax.set_title("Resíduos do modelo da Lição 2.3 contra a curva normal")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig1_residuos_normal.png", dpi=150)
    print("Figura gravada em resultados/fig1_residuos_normal.png")

    titulo(f"1.2 A distribuição de b^ quando o b verdadeiro é zero ({REPETICOES} sorteios)")
    # Embaralhar frac_paga entre os deputados do MESMO ano desfaz qualquer relação dela com o apoio, mas
    # mantém a distribuição de frac_paga em cada ano. Em cada sorteio, H0: b1 = 0 é verdadeira por construção.
    y, X = patsy.dmatrices(comum.F_EXP2, d, return_type="dataframe")
    j = list(X.columns).index("exec_pag")
    rng = np.random.default_rng(SEMENTE)
    grupos = d.groupby("ano").indices
    bs, ts = np.empty(REPETICOES), np.empty(REPETICOES)
    Xp = X.to_numpy().copy()
    yv = y.to_numpy().ravel()
    for r in range(REPETICOES):
        col = d["exec_pag"].to_numpy().copy()
        for idx in grupos.values():
            col[idx] = col[rng.permutation(idx)]
        Xp[:, j] = col
        b, sqr, *_ = np.linalg.lstsq(Xp, yv, rcond=None)
        resid = yv - Xp @ b
        sig2 = resid @ resid / gl
        cov = sig2 * np.linalg.inv(Xp.T @ Xp)
        bs[r], ts[r] = b[j], b[j] / np.sqrt(cov[j, j])
    c = comum.valor_critico(0.05, gl)
    print(f"média dos b^ sorteados = {br(bs.mean(), 4)}   (b verdadeiro: 0)")
    print(f"desvio-padrão dos b^ sorteados = {br(bs.std(ddof=1), 4)}   (erro-padrão da fórmula, no modelo real: {br(m.bse['exec_pag'], 4)})")
    print(f"fração dos sorteios com |t| > {br(c, 3)}: {pct((np.abs(ts) > c).mean())}   (a teoria diz 5%)")
    print(f"t observado nos dados reais = {br(m.tvalues['exec_pag'], 2)}; maior |t| entre os sorteios = {br(np.abs(ts).max(), 2)}")
    leia("O b^ varia de amostra para amostra: é uma variável aleatória, com média e desvio-padrão. O desvio-padrão da "
         "distribuição de b^ é o que o erro-padrão tenta ESTIMAR com uma amostra só. Aqui os dois batem.")
    leia(f"Com H0 verdadeira, a regra 'rejeite se |t| > {br(c, 2)}' erra em cerca de 5% dos sorteios: é o nível de "
         "significância, a probabilidade de rejeitar uma H0 verdadeira (erro tipo I).")
    leia(f"O t dos dados reais ({br(m.tvalues['exec_pag'], 1)}) está muito além de todos os {REPETICOES} sorteios. "
         "Se frac_paga não tivesse relação nenhuma com o apoio (dentro de cada ano), um t desse tamanho seria "
         "praticamente impossível. É essa a lógica do valor-p.")
    leia("Cuidado: o sorteio supõe que os deputados são independentes entre si. O mesmo deputado aparece em vários "
         "anos, e isso a fórmula do cap. 4 também ignora. O experimento 6 mostra quanto o erro-padrão cresce quando "
         "se leva isso em conta.")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(ts, bins=50, density=True, color="#9db4d6", label=f"t de {REPETICOES} sorteios com b = 0")
    x = np.linspace(-4.5, 4.5, 300)
    ax.plot(x, stats.t.pdf(x, gl), color="#c44e52", lw=2, label=f"t de Student com {gl} gl")
    for z in (-c, c):
        ax.axvline(z, color="black", lw=0.8, ls="--")
    ax.annotate(f"t observado = {br(m.tvalues['exec_pag'], 1)} →", xy=(4.4, 0.05), ha="right", fontsize=9)
    ax.set_xlim(-4.5, 4.5)
    ax.set_xlabel("estatística t de frac_paga")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Distribuição de t quando H0 é verdadeira")
    fig.tight_layout()
    fig.savefig(comum.RESULTADOS / "fig2_distribuicao_t.png", dpi=150)
    print("Figura gravada em resultados/fig2_distribuicao_t.png")


if __name__ == "__main__":
    main()
