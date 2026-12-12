# ADR-004 · Selado da carteira `selado`
Status: aceito
Contexto: a regra do enunciado manda comprar unidades inteiras do booster box; se ele não tiver preço no primeiro dia, usar o selado de maior preço com preço. A coleção 30th Celebration não tem produto "Booster Box". O selado de maior preço em 01/12 é um Case de atacado (Booster Bundle Case, cerca de US$ 1.500), que custa mais que os R$ 1.000 da carteira, então a regra literal compraria zero unidades e a carteira ficaria 100% em CDI.
Alternativas:
1. Regra literal: selado de maior preço. Resultado: carteira sem selado, que não mede o que se propõe medir.
2. Selado de maior preço cujo custo de compra (preço × PTAX de venda) caiba nos R$ 1.000.
Decisão: Resultado do cálculo (12/12, depois de rodar `src/carteira.py`): o selado escolhido foi "Costco Pokemon 30th Celebration 2-Pack Trainer Box and Booster Bundle", 1 unidade, sobra de R$ 12,24. A versão anterior deste ADR citava a Elite Trainer Box por engano: eu não tinha notado o item do Costco, que também cabe no orçamento. A regra não mudou, só o nome do candidato foi corrigido. Observação: é um produto exclusivo do Costco, o que pode afetar a liquidez.
Consequências: (+) a carteira realmente testa um selado; (−) é uma leitura minha da regra, e a diferença para a regra literal é declarada.
Requisitos: RF-14. Revisão: se o professor preferir a regra literal.