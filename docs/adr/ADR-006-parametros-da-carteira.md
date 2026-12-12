# ADR-006 · Parâmetros comuns das carteiras
Status: aceito
Decisão:
- Primeiro dia: 01/12/2026, o primeiro dia com preço e câmbio na minha série.
- Compra de cartas e selados: preço × PTAX de venda do dia. Venda (avaliação): preço × (1 − taxa) × PTAX de compra.
- Taxa de venda: 15% (hipótese do enunciado, validação pendente). O dashboard mostra com e sem taxa.
- Sobra em caixa rende o CDI em dia útil, com juros compostos. CDI só vai até 10/12 na minha silver; depois disso, rende 0 e isso é declarado.
- Preço ausente em um dia: usa o último preço observado, com o dia marcado. Nada é gravado na silver.
- Carteira `dolar`: R$ 1.000 convertidos pela PTAX de venda de 01/12, avaliados pela PTAX de compra de cada dia.
- Carteira `cdi`: R$ 1.000 corrigidos pelo CDI em dia útil.
- Último dia avaliado: 11/12 (último com PTAX de fechamento própria).
Consequências: janela de 10 dias, curta; o resultado descreve o período e não prevê o futuro.
Requisitos: RF-14, RF-15, RF-16.