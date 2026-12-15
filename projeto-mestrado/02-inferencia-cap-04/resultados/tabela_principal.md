# Tabelas no formato do cap. 4 (seção 4.6)

Geradas por `codigo/07_relatar.py`.

**Tabela 1. MQO de apoio_gov em frac_paga, deputado × ano**

| | (1) 2015-26 | (2) Temer | (3) Bolsonaro | (4) Lula 3 |
|---|---:|---:|---:|---:|
| frac_paga | 0,196 | 0,089 | 0,366 | 0,229 |
| | (0,031) | (0,049) | (0,090) | (0,048) |
| na_base | 0,274 | 0,266 | 0,254 | 0,279 |
| | (0,010) | (0,015) | (0,016) | (0,019) |
| lider | 0,045 | 0,058 | -0,026 | 0,123 |
| | (0,015) | (0,020) | (0,029) | (0,025) |
| pres_comissao | 0,003 | 0,011 | -0,022 | 0,021 |
| | (0,013) | (0,018) | (0,030) | (0,022) |
| dummies de ano | sim | sim | sim | sim |
| n | 5569 | 1443 | 1773 | 1756 |
| R² | 0,280 | 0,392 | 0,096 | 0,310 |
| deputados (grupos) | 1071 | 536 | 543 | 547 |

_Variável dependente: apoio_gov, fração das votações orientadas em que o deputado seguiu o governo (0 a 1). frac_paga = pago no ano ÷ autorizado da cota de emendas individuais (0 a 1)._  
_Erro-padrão entre parênteses, agrupado por deputado (o deputado aparece em vários anos; ver experimento 6)._  
_O painel é deputado × ano × governo: na coluna (1), 2016 entra com uma linha para Dilma e outra para Temer; as colunas (2) a (4) usam só os anos e as linhas de cada governo._  

**Tabela 2. MQO de dia_metade em apoio_gov, deputado × ano**

| | (1) Temer | (2) Bolsonaro | (3) Lula 3 | (4) Bolsonaro + partido | (5) Lula 3 + partido |
|---|---:|---:|---:|---:|---:|
| apoio_gov | -45,1 | -22,6 | -89,5 | 1,6 | -79,2 |
| | (14,6) | (10,3) | (8,1) | (23,4) | (11,3) |
| na_base | 6,2 | -3,1 | -8,0 | 11,2 | -24,1 |
| | (6,2) | (5,4) | (4,3) | (9,7) | (14,0) |
| lider | 18,1 | 4,8 | -5,9 | 2,1 | -8,3 |
| | (7,5) | (8,4) | (6,0) | (8,0) | (5,8) |
| pres_comissao | -2,8 | -5,2 | 0,5 | -0,7 | -0,3 |
| | (9,5) | (6,7) | (5,8) | (6,7) | (5,9) |
| frac_ff | -237,8 | -289,2 | -214,8 | -272,2 | -185,7 |
| | (12,5) | (20,7) | (16,3) | (21,3) | (18,7) |
| frac_pix |  | -205,6 | -221,2 | -183,4 | -197,1 |
| |  | (13,0) | (10,8) | (13,4) | (13,9) |
| dummies de ano | sim | sim | sim | sim | sim |
| dummies de partido | não | não | não | sim | sim |
| n | 1443 | 1529 | 977 | 1529 | 977 |
| R² | 0,611 | 0,408 | 0,490 | 0,439 | 0,516 |

_Variável dependente: dia_metade, dia do ano em que o deputado chegou à metade do que recebeu da cota no ano (1 a 365). Coeficiente negativo = recebe antes._  
_frac_ff e frac_pix: fração do pago do deputado que foi fundo a fundo (saúde) e transferência especial (Pix). Não havia Pix no governo Temer._  
_Erro-padrão entre parênteses, agrupado por deputado. Exclui o 1º ano de cada legislatura._  
