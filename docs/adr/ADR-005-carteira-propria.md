# ADR-005 · Regra da carteira `propria`
Status: aceito (definido antes do primeiro cálculo da carteira)
Contexto: o enunciado pede uma regra definida pela aluna, registrada em ADR com commit anterior ao primeiro cálculo.
Alternativas: repetir a cesta das mais caras (já coberta por `cesta_raras`); comprar as mais baratas acima de um piso de preço.
Decisão: dividir R$ 1.000 igualmente entre as cinco cartas mais baratas com `market_price` acima de US$ 5 no primeiro dia (01/12), sem Code Card, em unidades inteiras. A sobra fica em caixa rendendo CDI. Usa só preços de 01/12.
Consequências: (+) contrasta com a `cesta_raras`; (−) cartas baratas podem ter pouca liquidez, e o piso de US$ 5 é arbitrário.
Requisitos: RF-15. Revisão: nenhuma, pois a regra não muda depois do cálculo.