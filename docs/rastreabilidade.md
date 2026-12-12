# Rastreabilidade

| Requisito | Decisão | Componente | Evidência | Estado | Razão |
|---|---|---|---|---|---|
| RF-01 coletar os dados do dia | coleta diária agendada | `src/coletar.py`, `.github/workflows/coleta.yml` | `python src/listar_coleta.py` mostra 12 dias nas 3 fontes; execução manual verde no Actions | parcial | 12 dias de 14 possíveis: lacunas em 30/11 e 07/12, motivo não identificado |
| RF-02 não sobrescrever o bruto | checar `head_object` antes de gravar | `src/coletar.py` | segunda execução imprime "já existe, pulando" | atendido | |
| RF-03 silver no contrato comum | modelos Pydantic + Parquet com schema fixo | `src/modelos.py`, `src/silver.py` | schema do Parquet lido com `pyarrow`: `group_id` int32, `data` date32 | parcial | o contrato pede `moeda` e `fonte` nas colunas mínimas (gravadas); `DESCRIBE` do DuckDB mostra `group_id` como BIGINT, causa não confirmada |
| RF-04 preço ausente fica nulo | `Optional[float]` no modelo | `src/modelos.py` | `tests/test_modelos.py` (5 passed); produto 735958 em 02/12 com `market_price` NULL na gold | atendido | |
| RF-05 inválido vai para quarentena | `validar()` captura `ValidationError` | `src/silver.py` | log "registros em quarentena: 0" | parcial | o caminho existe, mas nenhum teste de unidade exercita um registro inválido na silver; só o modelo é testado |
| RF-06 converter para reais sem cotação posterior | `ASOF LEFT JOIN` por data | `src/gold.py` | `tests/test_cambio.py` (5 passed); 29/11 sem câmbio anterior fica nulo | atendido | testado em Python; o SQL foi conferido pela saída da gold |
| RF-07 gold em esquema estrela | 5 tabelas Parquet em `gold/group_id=24722/` | `src/gold.py` | fato 2693, dim_produto 225, dim_colecao 1, dim_data 12, dim_acabamento 2 | parcial | falta `fato_cambio_diario` com o CDI, previsto no enunciado |
| RF-08 reprocessar com um comando | `src/reprocessar.py` | `src/reprocessar.py` | duas execuções, fato com 2693 linhas nas duas | parcial | sobrescreve as mesmas chaves, mas não apaga silver e gold antes |
| RNF-01 sem segredo versionado | `.env` no `.gitignore`, secrets no Actions | `.gitignore` | `git log -p --all \| grep -cF "$SENHA"` retornou 0 | atendido | conferir de novo antes de entregar |
| RNF-02 coleta educada | User-Agent, timeout, retry com espera | `src/coletar.py` | leitura do código | parcial | sem pausa de 100 ms entre chamadas além de 0,2 s fixos; sem teste automatizado |
| RNF-03 dia sem coleta é lacuna | declarado no README | `README.md` | seção "Lacunas na série" | atendido | |

## Fora de escopo declarado

Perguntas 1 a 5, desafio da carteira e dashboard: não implementados.

## Limites conhecidos

- PTAX diária vazia na maior parte dos dias; câmbio vem de `raw/bcb_ptax_periodo/`, baixada em 12/12.
- 29/11 sem câmbio anterior (domingo, primeira PTAX em 30/11).