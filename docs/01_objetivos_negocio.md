# Objetivos de negócio

Persona: P1 (colecionadora) e P2 (operadora da coleta). Ver `docs/00_persona.md`.

## Direcionadores

- **DN-01 · Decidir com série histórica.** Sem histórico, a P1 só vê o preço de hoje.
- **DN-02 · Separar carta e dólar.** A alta em reais mistura o preço da carta com o câmbio.
- **DN-03 · Série contínua.** Um dia sem coleta não se recupera.

## Objetivos

| ID | Objetivo | Direcionador | Métrica | Como medir | Meta |
|---|---|---|---|---|---|
| OBJ-01 | Série bruta diária sem lacunas | DN-03 | dias com os 4 arquivos gravados | `python src/listar_coleta.py` | 12 dias coletados de 14 possíveis (29/11 a 12/12); lacunas em 30/11 e 07/12 (medido) |
| OBJ-02 | Preços em reais pela PTAX do dia ou do último dia útil anterior | DN-02 | linhas de preço com `market_price_brl` preenchido | consulta na gold | 100% dos dias com PTAX anterior (hipótese, validação pendente) |
| OBJ-03 | Responder quais cartas mais valorizaram, separando carta e câmbio | DN-01, DN-02 | ranking com 3 efeitos (carta, câmbio, cruzado) | tabela na gold | pergunta 1 respondida |
| OBJ-04 | Comparar selado e cartas avulsas | DN-01 | índice base 100 dos dois grupos | tabela na gold | pergunta 2 respondida |
| OBJ-05 | Silver no contrato comum da turma | DN-01 | colunas e tipos iguais ao enunciado | `DESCRIBE` no DuckDB | 100% iguais |

## Restrições

- Coleta educada: User-Agent próprio, pausa entre chamadas, uma coleta por dia.
- Nenhum segredo no Git.
- Raw imutável: nunca sobrescrever nem apagar.
- Escrever só nos prefixos da coleção 24722.

## Fora de escopo (por falta de tempo, declarado)

- Perguntas 3, 4 e 5 e o desafio da carteira (dependem de dados dos colegas ou de mais tempo).
- Dashboard completo.

## Hipóteses

- Metas sem medição ficam marcadas como "hipótese, validação pendente".