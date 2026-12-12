# ADR-001 · Gold em esquema estrela
Status: aceito
Contexto: as perguntas agregam preço por produto, data e coleção.
Alternativas: tabela única larga; esquema estrela.
Decisão: fato de preço e fato de câmbio com dimensões de produto, coleção, data e acabamento, em Parquet no DuckDB.
Consequências: (+) consultas simples e reaproveitáveis; (−) mais tabelas para manter.
Requisitos: RF-07. Revisão: se entrarem outras coleções na gold.