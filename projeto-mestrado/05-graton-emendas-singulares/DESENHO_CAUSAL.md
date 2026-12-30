# Como afirmar que a regra causou a mudança, e que a barganha acabou (ou não)

O [GUIA](GUIA.md) termina com duas coisas que os dados ainda não permitem dizer. Este arquivo propõe um desenho para cada uma. Os pilotos citados estão em [`tab10_viabilidade_causal.md`](resultados/tab10_viabilidade_causal.md) (script `08`). É uma proposta para discutir com a orientação, e não um pré-registro.

## Afirmação 1: "a regra causou a queda do prêmio político"

**O que falta:** saber o que teria acontecido com o prêmio depois de 2014 **sem** a regra. Para isso é preciso um dinheiro parecido, no mesmo ano e no mesmo lugar, que a regra não atingiu.

### Desenho principal: diferença tripla por município

Comparar, no mesmo município e ano, dois tipos de repasse federal:

- **atingido:** convênios que vêm de emenda individual;
- **não atingido:** convênios que o ministério concede por escolha própria.

E dois tipos de município: prefeito de partido da coligação e prefeito de fora. A conta tem três diferenças:

1. aliado menos não aliado (o prêmio);
2. depois de 2014 menos antes (a mudança do prêmio);
3. emenda menos repasse livre (a mudança que é só da regra).

```
y(m,t,k) = b · aliado(m,t) × depois(t) × emenda(k) + EF(município × ano) + EF(tipo × ano) + EF(município × tipo) + aliado(m,t) × emenda(k) + u
```

`k` é o tipo de repasse e `b` é o efeito da regra sobre o prêmio. Os efeitos fixos de município × ano tiram tudo o que atinge o município naquele ano: recessão, impeachment, capacidade da prefeitura. Recessão e impeachment só atrapalham se mudaram o prêmio de um tipo de repasse e não do outro.

**O alinhamento também precisa ser "sorteado".** Prefeito aliado não é acaso. Nas eleições decididas por margem pequena, quem ganha é quase um sorteio. Repetir a conta só nesses municípios é a **regressão descontínua**, usada no Brasil por Brollo e Nannicini (*APSR*, 2012).

**Condições para acreditar no resultado**

| Condição | Como checar |
|---|---|
| Antes de 2014, os dois prêmios andavam em paralelo | gráfico ano a ano, 2009-2013; os coeficientes devem ficar perto de zero |
| O corte não é inventado | fingir que a regra veio em 2011 ou 2012; não deve aparecer efeito |
| O governo não migrou a barganha para o repasse livre | olhar cada tipo separado |

A última é a mais séria. Se o governo passou a premiar aliados pelo repasse livre, a diferença tripla **exagera** o efeito da regra. Mas essa migração é justamente a resposta da segunda afirmação.

**Dados:** convênios do Transferegov (antigo Siconv), prefeitos eleitos e margens do TSE, e a coligação que já temos. Falta conferir se dá para separar bem, desde 2009, o convênio que veio de emenda.

### Segunda fonte: a regra das emendas de bancada, dois anos depois

A LDO de 2016 (Lei 13.242/2015, art. 68) tornou obrigatória parte das emendas de bancada estadual. Temos então dois tratamentos em datas diferentes. O piloto mostra o empenhado, em % do aprovado:

| | 2013 | 2014 | 2015 | 2016 |
|---|---|---|---|---|
| Individuais (obrigatórias desde 2014) | 47,3 | 66,3 | 29,6 | 70,0 |
| De bancada (parte obrigatória desde 2016) | 1,0 | 2,2 | 0,9 | 37,1 |

**Leitura:** cada tipo sobe no ano em que a sua regra começa, e em 2014 o que não era obrigatório continua perto de zero. É um bom argumento sobre o **nível** de execução. Não serve para o **prêmio político**: com 1% executado, não há diferença entre aliados e oposição para medir. E 2015 lembra que a regra não protegeu do ajuste fiscal.

### Terceira fonte: os estados

As assembleias copiaram a regra em anos diferentes, segundo o [Estudo da Consultoria da Câmara de 2025](https://www2.camara.leg.br/orcamento-da-uniao/estudos/2025/Estudoimpositividadelocal.pdf/view): Pará, Roraima e Distrito Federal em 2014, Mato Grosso do Sul em 2017, Minas Gerais em 2018, São Paulo e Sergipe em 2022, Pernambuco e Bahia em 2023, entre outros. No Paraná, no Rio Grande do Sul e no Espírito Santo o estudo não encontrou a regra. É o **diferenças em diferenças escalonado**: quem ainda não adotou serve de comparação para quem adotou. Responde à pergunta geral (a impositividade reduz a barganha?), e não ao caso federal. O custo é alto: execução por deputado estadual e votações de cada assembleia.

## Afirmação 2: "a barganha acabou"

**Nenhum teste prova um zero.** "Não achei diferença" pode ser só falta de precisão. Dá para afirmar algo mais forte e verificável: **"se ainda existe prêmio, ele é menor que X"**. São três passos.

**1. Fixar o X antes de olhar.** Por exemplo, um quarto do prêmio de empenho de antes de 2014: 3 p.p.

**2. Testar a equivalência.** Só se afirma "menor que X" se o intervalo de confiança de 90% inteiro ficar abaixo de X. Para a coligação, de 2014 a 2018:

| Medida | Prêmio (p.p.) | Intervalo de 90% | Dá para afirmar "menor que 3 p.p."? |
|---|---|---|---|
| Empenhado | −1,1 | −2,9 a 0,7 | sim |
| Pago até o ano seguinte | 1,1 | −1,4 a 3,6 | não |

**3. Repetir em todas as moedas.** Para dizer que a barganha acabou, o prêmio precisa ser pequeno em todas. Se cai numa e sobe noutra, ela mudou de lugar.

| Moeda | Medida | Situação |
|---|---|---|
| Emenda individual, valor | empenhado | testado aqui |
| Emenda individual, momento | dias até o pagamento | 2015 em diante, no gold; antes, SIGA mensal desde 2010 |
| Repasses livres | convênios a prefeitos aliados | sai do desenho principal |
| Emendas de comissão e de relator | valor por apoiador | comissão na saúde, 2025-26: feito em [MOEDAS](MOEDAS.md); o resto só tem apoiadores, sem valor |
| Ministérios | pastas por cadeira do partido | já temos |

**O piloto sugere que não acabou.** Acompanhamos os mesmos deputados quando o partido deles entra ou sai da coligação:

| Mudança ao entrar na coligação | Até 2013 | 2014 a 2018 |
|---|---|---|
| Empenhado | +4,5 p.p. (p = 0,141) | +2,5 p.p. (p = 0,072) |
| Pago até o ano seguinte | +5,0 p.p. (p = 0,164) | **+7,1 p.p. (p = 0,008)** |

Depois da regra, entrar na coligação ainda vai com mais **pagamento**. São só 12 mudanças de partido em cada período, então é um indício, e não um resultado.

**O mesmo piloto é um alerta para a afirmação 1.** Nele, a queda do prêmio de empenho não aparece: a diferença entre os períodos é −2,0 p.p. (p = 0,548; por permutação, 0,719). Parte dos 11,8 p.p. de antes de 2014 pode refletir quais partidos costumam estar no governo, e não o fato de estar nele.

## Ordem sugerida

**Decisão de 30/12/2026:** o foco passa a ser a afirmação 2 (passo 3). Ver [MOEDAS](MOEDAS.md). Os passos 1, 2 e 4 ficam guardados.

1. **Convênios:** baixar, separar emenda de repasse livre e fazer o gráfico de 2009 a 2013. Se os prêmios não andavam em paralelo, o desenho cai aqui, com pouco custo.
2. **Diferença tripla** e, depois, a versão com eleições apertadas.
3. **Quadro das moedas**, com o X fixado antes.
4. **Estados**, só se o passo 1 falhar ou como capítulo à parte.

## O que você poderá afirmar se tudo der certo

- **Afirmação 1:** "a execução obrigatória reduziu em *b* pontos o prêmio de municípios aliados nas emendas, em comparação com repasses que ela não atingiu". Vale para municípios, e o elo com o deputado passa pelo partido.
- **Afirmação 2:** "nas moedas que medimos, o prêmio que resta é menor que X", ou "a barganha passou de A para B". Nunca "acabou" sem qualificação, porque sempre pode existir uma moeda que não medimos.
