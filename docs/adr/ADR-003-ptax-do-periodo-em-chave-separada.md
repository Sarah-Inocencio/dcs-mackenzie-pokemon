# ADR-003 · PTAX do período em chave separada
Status: aceito
Contexto: a PTAX diária veio vazia em quase todos os dias úteis.
Alternativas: sobrescrever `raw/bcb_ptax/` (viola o raw imutável); deixar sem câmbio.
Decisão: gravar a PTAX de 29/11 a 12/12, baixada em 12/12, em `raw/bcb_ptax_periodo/`.
Consequências: (+) raw preservado e câmbio completo; (−) o câmbio vem de uma consulta posterior, declarada no README.
Requisitos: RF-06. Revisão: se a coleta diária da PTAX passar a funcionar.