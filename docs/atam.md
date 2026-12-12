# ATAM

Avaliação feita por mim sobre a arquitetura que construí (raw, silver e gold no RustFS da turma, coleta no GitHub Actions). Só uso evidência que existe no repositório ou no lake.

## Drivers de negócio

- DN-01: decidir com série histórica.
- DN-02: separar efeito da carta e do câmbio.
- DN-03: série contínua, porque um dia sem coleta não se recupera.

## Utility tree

| Atributo | Refinamento | Cenário | Importância | Dificuldade |
|---|---|---|---|---|
| Confiabilidade | Continuidade da série | C-01, C-03 | Alta | Média |
| Adequação funcional | Câmbio correto | C-02 | Alta | Alta |
| Segurança | Segredo no repositório público | C-04 | Alta | Baixa |
| Manutenibilidade | Reprocessar sem duplicar | C-05 | Média | Média |

## Cenários

### C-01 · Servidor da turma fora do ar
| Parte | Conteúdo |
|---|---|
| Fonte | infraestrutura do lake da turma |
| Estímulo | conexão com o armazenamento expira na hora da coleta |
| Ambiente | 29/11, primeira coleta |
| Artefato | `src/coletar.py` |
| Resposta | o programa falha sem gravar nada; rodo de novo quando o servidor volta |
| Medida | o dia é gravado na chave do próprio dia ou declarado como lacuna |
- Evidência: `curl` devolveu 000 por algumas horas; depois a execução manual no Actions ficou verde e a coleta de 29/11 existe no lake (`listar_coleta.py`).
- Lacuna: não há repetição automática se o servidor continuar fora após as tentativas.

### C-02 · PTAX diária vazia
| Parte | Conteúdo |
|---|---|
| Fonte | API da PTAX |
| Estímulo | consulta por dia devolve `"value": []` |
| Ambiente | dias úteis de dezembro |
| Artefato | `raw/bcb_ptax/` e `src/gold.py` |
| Resposta | grava a resposta como veio e baixa o período inteiro em chave separada |
| Medida | todo dia útil com preço tem câmbio anterior, exceto 29/11 |
- Evidência: só 02/12 e 03/12 tinham boletim na coleta diária; `silver/cambio_diario` tem 10 dias úteis; a gold mostra só 29/11 sem câmbio.
- Risco: o câmbio vem de uma consulta feita em 12/12, não da coleta diária.

### C-03 · Dia sem coleta
| Parte | Conteúdo |
|---|---|
| Fonte | agendador ou operadora |
| Estímulo | coleta não roda |
| Ambiente | 30/11 e 07/12 |
| Artefato | série bruta |
| Resposta | o dia fica como lacuna declarada, sem dado inventado |
| Medida | lacunas listadas no README |
- Evidência: `listar_coleta.py` mostra 12 dias; README declara as duas lacunas.
- Lacuna: motivo não identificado, e não há alerta quando a coleta falha.

### C-04 · Senha da turma no repositório público
| Parte | Conteúdo |
|---|---|
| Fonte | erro humano |
| Estímulo | `.env` é commitado |
| Ambiente | repositório público |
| Artefato | Git e Actions |
| Resposta | `.env` no `.gitignore`; Actions usa secrets |
| Medida | busca da senha no histórico retorna 0 |
- Evidência: `git log -p --all | grep -cF "$SENHA"` retornou 0 em 12/12.

### C-05 · Reprocessar duas vezes
| Parte | Conteúdo |
|---|---|
| Fonte | operadora |
| Estímulo | roda `reprocessar.py` de novo |
| Ambiente | silver e gold já existem |
| Artefato | `silver.py`, `gold.py` |
| Resposta | regrava as mesmas chaves |
| Medida | `fato_preco_diario` com 2693 linhas nas duas execuções |
- Evidência: duas execuções com a mesma contagem.
- Lacuna: o script não apaga silver e gold antes de reconstruir.

## Descobertas

- **Ponto de sensibilidade:** a regra do câmbio (última cotação até o dia). Mudá-la altera todos os valores em reais.
- **Trade-off:** gravar a PTAX do período em chave nova preserva o raw imutável, mas o câmbio deixa de vir da coleta diária.
- **Riscos:** credencial única compartilhada pela turma; disparo automático das 18h ainda não confirmado por mim; série de apenas 12 dias.
- **Não-risco:** segredo versionado (busca retornou 0).
- **Tema de risco:** dependência de serviços externos (lake da turma, API do Banco Central) sem alerta de falha.
- **Ponto de sensibilidade:** a taxa de venda de 15% e o spread entre PTAX de compra e de venda. No selado, o retorno foi -20,13% com taxa e -6,25% sem. Risco: a cesta_raras comprou 0 cartas pela regra literal.