# Especificação

Origem: `docs/00_persona.md` e `docs/01_objetivos_negocio.md`.

## Requisitos funcionais

### RF-01 · Coletar os dados do dia
- Origem: OBJ-01
- Dado que é um novo dia, quando o coletor roda, então grava `products.json`, `prices.json`, `cotacao.json` e `cdi.json` em `raw/.../group_id=24722/data=AAAA-MM-DD/`.
- Verificação: `python src/listar_coleta.py` mostra o dia nas três fontes.

### RF-02 · Não sobrescrever o bruto
- Origem: OBJ-01
- Dado que a chave do dia já existe, quando o coletor roda de novo, então ele pula a gravação e não altera o objeto.
- Verificação: rodar `python src/coletar.py` duas vezes; a segunda imprime "já existe, pulando".

### RF-03 · Gerar a silver no contrato comum
- Origem: OBJ-05
- Dado o bruto de um dia, quando o comando de silver roda, então gera Parquet de `colecao`, `produto`, `preco_diario`, `cambio_diario` e `cdi_diario` com as colunas e tipos do enunciado.
- Verificação: `DESCRIBE` no DuckDB bate com o contrato.

### RF-04 · Preço ausente fica nulo
- Origem: OBJ-05
- Dado um produto sem `marketPrice`, quando a silver é gerada, então `market_price` fica nulo e não vira zero.
- Verificação: teste de unidade com um preço `null`.

### RF-05 · Registro inválido vai para quarentena
- Origem: OBJ-05
- Dado um registro que falha no modelo Pydantic, quando a silver é gerada, então ele é gravado em `quarentena/` com o motivo e a contagem aparece no log.
- Verificação: teste de unidade com um registro inválido.

### RF-06 · Converter preço para reais
- Origem: OBJ-02
- Dado o preço do dia D, quando a gold é gerada, então usa a PTAX de fechamento de D, ou a do dia útil anterior mais próximo, nunca uma posterior, e guarda `market_price_brl` e `data_ptax`.
- Verificação: teste de unidade com a semana de fim de semana, em que sábado e domingo usam a PTAX de sexta.

### RF-07 · Gold em esquema estrela
- Origem: OBJ-03, OBJ-04
- Dado a silver, quando a gold é gerada, então existem `fato_preco_diario`, `dim_produto`, `dim_colecao`, `dim_data` e `dim_acabamento`.
- Verificação: consulta `SHOW TABLES` no DuckDB.

### RF-08 · Reprocessar com um comando
- Origem: OBJ-05
- Dado silver e gold apagadas, quando o comando único roda, então elas são reconstruídas do bruto, sem linhas duplicadas.
- Verificação: rodar duas vezes e comparar as contagens.

### RF-09 · Pergunta 1: cartas que mais valorizaram
- Origem: OBJ-03
- Dado a gold, quando o dashboard abre, então mostra os dez maiores ganhos e as dez maiores perdas em reais entre o primeiro e o último dia com câmbio, só para cartas acima de US$ 1 no primeiro dia, sem Code Card, com a variação dividida em efeito da carta, efeito do câmbio e efeito cruzado.
- Verificação: conferir à mão uma linha da tabela (preço em dólar, câmbio e variação).

### RF-10 · Pergunta 2: selado contra cartas
- Origem: OBJ-04
- Dado a gold, quando o dashboard abre, então mostra um gráfico de linhas com índice base 100 para a média dos selados e a soma das cartas de raridade Double Rare em diante.
- Verificação: o primeiro ponto dos dois índices é 100.

### RF-11 · Pergunta 4: concentração de valor
- Origem: OBJ-03
- Dado a gold, quando o dashboard abre, então mostra a participação de cada raridade no valor total das cartas no último dia com câmbio, em reais, sem Code Card, e o número de cartas que somam 80% do valor.
- Verificação: as participações somam 100%.
### RF-12 · Pergunta 3: coleção da turma que mais valorizou
- Origem: OBJ-03
- Dado a silver de todas as coleções com contrato válido, quando o dashboard abre, então mostra o índice base 100 do valor de um exemplar de cada carta (sem Code Card), em reais pela PTAX do grupo 24722, de 01/12 a 11/12, com a PTAX em índice base 100, destacando a coleção da autora. Coleções com menos de 5 dias na janela ficam de fora, com aviso.
- Verificação: o primeiro ponto de cada linha é 100.

### RF-13 · Pergunta 5: risco e retorno das cartas da turma
- Origem: OBJ-03
- Dado a mesma base, quando o dashboard abre, então mostra, para cartas acima de US$ 5 no primeiro dia da janela, o retorno no período contra o desvio-padrão dos retornos diários.
- Verificação: conferir à mão uma carta (retorno e desvio-padrão).
### RF-14 · Carteiras `selado`, `cesta_raras`, `dolar` e `cdi`
- Origem: OBJ-03
- Dado R$ 1.000 em 01/12, quando o cálculo roda, então cada carteira é montada pelas regras dos ADR-004 e ADR-006 (unidades inteiras, sobra em caixa, PTAX de venda na compra e de compra na avaliação) e avaliada todo dia até 11/12 com e sem taxa de venda.
- Verificação: teste de unidade com valores fictícios, e acrescentar dias posteriores à silver não muda a composição.

### RF-15 · Carteira `propria`
- Origem: OBJ-03
- Dado a regra do ADR-005, quando o cálculo roda, então compra as cinco cartas mais baratas acima de US$ 5 em 01/12, em unidades inteiras.
- Verificação: teste de unidade da escolha das cartas.

### RF-16 · Resultado no contrato da turma
- Origem: OBJ-03
- Dado o cálculo, quando termina, então grava `gold_turma/carteira/group_id=24722/carteira.parquet` com data, group_id, carteira, valor_brl, retorno_acumulado e taxa_venda, e o dashboard mostra retorno acumulado, excesso sobre o CDI, perda máxima e dias com preço carregado.
- Verificação: DESCRIBE do arquivo igual ao contrato.

## Requisitos não funcionais

### RNF-01 · Sem segredo versionado
- Dado o repositório, quando se procura a senha no histórico, então ela não aparece.
- Verificação: `git log -p --all | grep -cF "$SENHA"` retorna 0.

### RNF-02 · Coleta educada
- Dado uma requisição, então ela leva User-Agent próprio, timeout e repetição com espera crescente.
- Verificação: leitura de `src/coletar.py`.

### RNF-03 · Dia sem coleta é lacuna
- Dado um dia sem coleta, então ele é declarado no README e nunca preenchido com dado inventado.
- Verificação: seção "Lacunas" do README.

## Fora de escopo

Perguntas 3, 4 e 5, desafio da carteira e dashboard completo (ver objetivos).