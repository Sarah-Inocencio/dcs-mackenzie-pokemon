# Tarefas

Cada tarefa cita o requisito que atende e o teste ou comando que a prova.
Status: [ ] pendente, [x] concluída.

| ID | Tarefa | Requisitos | Arquivos | Verificação | Status |
|---|---|---|---|---|---|
| T-01 | Coletor diário gravando no bruto | RF-01, RF-02, RNF-02 | `src/coletar.py` | `python src/listar_coleta.py` lista 14 dias | [x] |
| T-02 | Agendamento diário | RF-01 | `.github/workflows/coleta.yml` | execução manual verde na aba Actions | [x] |
| T-03 | Modelos Pydantic da silver | RF-03, RF-04, RF-05 | `src/modelos.py`, `tests/test_modelos.py` | `pytest tests/test_modelos.py` | [ ] |
| T-04 | Gerador da silver (lê o bruto, grava Parquet) | RF-03, RF-04, RF-05 | `src/silver.py`, `tests/test_silver.py` | `pytest tests/test_silver.py` e `DESCRIBE` no DuckDB | [ ] |
| T-05 | Conversão para reais com ASOF JOIN | RF-06 | `src/gold.py`, `tests/test_cambio.py` | `pytest tests/test_cambio.py` (fim de semana usa a PTAX de sexta) | [ ] |
| T-06 | Gold em esquema estrela | RF-07 | `src/gold.py` | `SHOW TABLES` no DuckDB | [ ] |
| T-07 | Comando único de reprocessamento | RF-08 | `src/reprocessar.py` | rodar duas vezes e comparar contagens | [ ] |
| T-08 | Busca de segredos | RNF-01 | (nenhum) | `git log -p --all \| grep -cF "$SENHA"` retorna 0 | [x] |
| T-09 | Declarar lacunas no README | RNF-03 | `README.md` | seção "Lacunas na série" | [x] |
| T-10 | Dashboard com perguntas 1 e 2 | RF-09, RF-10 | `dashboard/app.py` | `streamlit run dashboard/app.py` abre e mostra as duas perguntas | [x] |
| T-11 | Dashboard: pergunta 4 | RF-11 | `dashboard/app.py` | participações somam 100% | [x] |
| T-12 | Dashboard: pergunta 3 | RF-12 | `dashboard/app.py` | primeiro ponto = 100 | [x] |
| T-13 | Dashboard: pergunta 5 | RF-13 | `dashboard/app.py` | conferência manual de uma carta | [x] |
| T-14 | Cálculo das carteiras (funções puras com teste) | RF-14, RF-15 | `src/carteira.py`, `tests/test_carteira.py` | `pytest tests/test_carteira.py` | [x] |
| T-15 | Gravar contrato da turma e mostrar no dashboard | RF-16 | `src/carteira.py`, `dashboard/app.py` | DESCRIBE bate com o contrato | [x] |
## Ordem de execução

T-03 → T-04 → T-05 → T-06 → T-07

## Cobertura

| Requisito | Tarefas |
|---|---|
| RF-01 | T-01, T-02 |
| RF-02 | T-01 |
| RF-03 | T-03, T-04 |
| RF-04 | T-03, T-04 |
| RF-05 | T-03, T-04 |
| RF-06 | T-05 |
| RF-07 | T-06 |
| RF-08 | T-07 |
| RNF-01 | T-08 |
| RNF-02 | T-01 |
| RNF-03 | T-09 |