# ADR-002 · Câmbio pela última cotação conhecida
Status: aceito
Contexto: o preço existe todo dia, a PTAX só em dia útil.
Alternativas: JOIN por data igual (deixa fim de semana sem câmbio); cotação mais próxima (usaria cotação futura).
Decisão: `ASOF LEFT JOIN` com `data_preco >= data_ptax`, nunca usando cotação posterior.
Consequências: (+) regra verificável (`tests/test_cambio.py`); (−) 29/11 fica sem câmbio, pois a primeira PTAX é 30/11.
Requisitos: RF-06. Revisão: se a coleta começar antes de um dia útil.