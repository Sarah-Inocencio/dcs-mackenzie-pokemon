# Rastreabilidade

| Requisito | Decisão | Componente | Evidência | Estado | Razão |
|---|---|---|---|---|---|
| RF-01 coletar os dados do dia | coleta diária agendada | `src/coletar.py`, `.github/workflows/coleta.yml` | `python src/listar_coleta.py` mostra 12 dias nas 3 fontes; execução manual verde no Actions | parcial | 12 dias de 14 possíveis: lacunas em 30/11 e 07/12, motivo não identificado |
| RF-02 não sobrescrever o bruto | checar `head_object` antes de gravar | `src/coletar.py` | segunda execução imprime "já existe, pulando" | atendido | |
| RF-03 silver no contrato comum | modelos Pydantic + Parquet com schema fixo | `src/modelos.py`, `src/silver.py` | schema do Parquet lido com `pyarrow`: `group_id` int32, `data` date32 | parcial | o contrato pede `moeda` e `fonte` nas colunas mínimas (gravadas); `DESCRIBE` do DuckDB mostra `group_id` como BIGINT, causa não confirmada |
| RF-04 preço ausente fica nulo | `Optional[float]` no modelo | `src/modelos.py` | `tests/test_modelos.py` (5 passed); produto 735958 em 02/12 com `market_price` NULL na gold | atendido | |
RF-05: estado atendido só depois de o test_silver.py passar, com evidência tests/test_silver.py. Honestamente, o teste exercita os modelos e não o fluxo completo da silver.py, então se preferir mantenha parcial com essa razão.
| RF-06 converter para reais sem cotação posterior | `ASOF LEFT JOIN` por data | `src/gold.py` | `tests/test_cambio.py` (5 passed); 29/11 sem câmbio anterior fica nulo | atendido | testado em Python; o SQL foi conferido pela saída da gold |
RF-07: estado atendido, evidência "6 tabelas na gold, fato_cambio_diario com 14 linhas". Na razão: "CDI da silver só vai até 10/12, então 11 e 12/12 ficam com cdi_dia = 0".
| RF-08 reprocessar com um comando | `src/reprocessar.py` | `src/reprocessar.py` | duas execuções, fato com 2693 linhas nas duas | parcial | sobrescreve as mesmas chaves, mas não apaga silver e gold antes |
| RNF-01 sem segredo versionado | `.env` no `.gitignore`, secrets no Actions | `.gitignore` | `git log -p --all \| grep -cF "$SENHA"` retornou 0 | atendido | conferir de novo antes de entregar |
| RNF-02 coleta educada | User-Agent, timeout, retry com espera | `src/coletar.py` | leitura do código | parcial | sem pausa de 100 ms entre chamadas além de 0,2 s fixos; sem teste automatizado |
| RNF-03 dia sem coleta é lacuna | declarado no README | `README.md` | seção "Lacunas na série" | atendido | |
| RF-11 pergunta 4: concentração de valor | participação por raridade no último dia | `dashboard/app.py` | participações somam 100%; contagem de cartas para 80% | atendido | cada acabamento conta como uma linha; série de 12 dias |
| RF-12 pergunta 3: coleção da turma que mais valorizou | índice base 100 em reais, PTAX do grupo 24722, janela 01/12 a 11/12 | `dashboard/app.py` | primeiro ponto de cada linha igual a 100; tabela de coleções incluídas e excluídas | atendido | exclui coleções sem dado em 01/12 ou com menos de 5 dias; só cartas com preço em todos os dias; série de 11 dias |
| RF-13 pergunta 5: risco e retorno | retorno e desvio-padrão dos retornos diários em reais | `dashboard/app.py` | conferência manual do retorno de uma carta (nome: ESCREVA AQUI) | parcial | volatilidade não conferida à mão; poucos dias por carta |
| RF-14 carteiras selado, cesta_raras, dolar e cdi | ADR-004, ADR-006 | `src/carteira.py` | `tests/test_carteira.py`; saída do cálculo de 12/12 | parcial | `cesta_raras` compra 0 de 10 cartas pela regra literal (igual ao CDI); falta o teste de que dias posteriores não mudam a composição |
| RF-15 carteira propria | ADR-005 | `src/carteira.py` | `test_propria_pega_as_mais_baratas_acima_do_piso`; 5 de 5 cartas compradas | atendido | |
| RF-16 resultado no contrato da turma | ADR-006 | `src/carteira.py`, `dashboard/app.py` | `DESCRIBE` do arquivo conferido; 110 linhas | parcial | placar da turma não implementado |

## Fora de escopo declarado

Perguntas 1 a 5, desafio da carteira e dashboard: não implementados.

## Limites conhecidos

- PTAX diária vazia na maior parte dos dias; câmbio vem de `raw/bcb_ptax_periodo/`, baixada em 12/12.
- 29/11 sem câmbio anterior (domingo, primeira PTAX em 30/11).