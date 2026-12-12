import os
import duckdb
import streamlit as st
from dotenv import load_dotenv

load_dotenv(".env")
B = os.environ["S3_BUCKET"]
G = os.environ["GROUP_ID"]
RARAS = ("Double Rare", "Illustration Rare", "Special Illustration Rare",
         "Futuristic Rare", "Pikachu Rare", "RGB Rare")


@st.cache_data(ttl=600)
def consulta(sql):
    host = os.environ["S3_ENDPOINT"].replace("https://", "")
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"""CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
      SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
      REGION '{os.environ.get("S3_REGION", "us-east-1")}', URL_STYLE 'path', USE_SSL true)""")
    g = f"s3://{B}/gold/group_id={G}"
    con.execute(f"CREATE VIEW fato AS SELECT * FROM '{g}/fato_preco_diario.parquet'")
    con.execute(f"CREATE VIEW prod AS SELECT * FROM '{g}/dim_produto.parquet'")
    return con.execute(sql).df()


st.set_page_config(page_title="Cartas Pokémon: 30th Celebration", layout="wide")
st.title("30th Celebration: preços em reais")
st.caption("Preços do TCGplayer em dólar (vendas recentes nos EUA, sem frete nem taxas), "
           "convertidos pela PTAX de venda do dia ou do último dia útil anterior. "
           "Série curta (29/11 a 12/12, com lacunas em 30/11 e 07/12): descreve o período, não prevê o futuro. "
           "29/11 não tem câmbio anterior, então a comparação começa no primeiro dia com câmbio.")

# ---------------- Pergunta 1 ----------------
st.header("1. Quais cartas mais valorizaram e quais mais desvalorizaram?")
moeda = st.radio("Ranking por variação em:", ["reais", "dólar"], horizontal=True)

sql1 = """
WITH f AS (
  SELECT x.data, x.product_id, x.acabamento, x.market_price, x.cotacao_aplicada,
         p.nome, p.raridade, p.image_url, p.url
  FROM fato x JOIN prod p ON p.product_id = x.product_id
  WHERE p.tipo_produto = 'carta' AND coalesce(p.raridade, '') <> 'Code Card'
    AND x.market_price IS NOT NULL AND x.cotacao_aplicada IS NOT NULL
),
a AS (SELECT * FROM f WHERE data = (SELECT min(data) FROM f)),
b AS (SELECT * FROM f WHERE data = (SELECT max(data) FROM f))
SELECT a.nome, a.raridade, a.acabamento, a.image_url, a.url,
       a.data AS data_ini, b.data AS data_fim,
       a.market_price AS usd_ini, b.market_price AS usd_fim,
       a.market_price * a.cotacao_aplicada AS brl_ini,
       b.market_price * b.cotacao_aplicada AS brl_fim,
       b.market_price / a.market_price - 1 AS efeito_carta,
       b.cotacao_aplicada / a.cotacao_aplicada - 1 AS efeito_cambio,
       (b.market_price / a.market_price - 1) * (b.cotacao_aplicada / a.cotacao_aplicada - 1) AS efeito_cruzado,
       (b.market_price * b.cotacao_aplicada) / (a.market_price * a.cotacao_aplicada) - 1 AS var_brl
FROM a JOIN b ON a.product_id = b.product_id AND a.acabamento = b.acabamento
WHERE a.market_price > 1
"""
d1 = consulta(sql1)
if d1.empty:
    st.warning("Nenhuma carta encontrada para a pergunta 1.")
else:
    st.write(f"Período: {d1['data_ini'].iloc[0]} a {d1['data_fim'].iloc[0]} · {len(d1)} cartas acima de US$ 1 no primeiro dia.")
    chave = "var_brl" if moeda == "reais" else "efeito_carta"
    cols = ["image_url", "nome", "raridade", "acabamento", "brl_ini", "brl_fim",
            "usd_ini", "usd_fim", "efeito_carta", "efeito_cambio", "efeito_cruzado", "var_brl", "url"]
    cfg = {
        "image_url": st.column_config.ImageColumn("Imagem"),
        "url": st.column_config.LinkColumn("TCGplayer", display_text="abrir"),
        "brl_ini": st.column_config.NumberColumn("R$ inicial", format="%.2f"),
        "brl_fim": st.column_config.NumberColumn("R$ atual", format="%.2f"),
        "usd_ini": st.column_config.NumberColumn("US$ inicial", format="%.2f"),
        "usd_fim": st.column_config.NumberColumn("US$ atual", format="%.2f"),
        "efeito_carta": st.column_config.NumberColumn("Efeito carta", format="percent"),
        "efeito_cambio": st.column_config.NumberColumn("Efeito câmbio", format="percent"),
        "efeito_cruzado": st.column_config.NumberColumn("Efeito cruzado", format="percent"),
        "var_brl": st.column_config.NumberColumn("Variação em R$", format="percent"),
    }
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Dez que mais valorizaram")
        st.dataframe(d1.sort_values(chave, ascending=False).head(10)[cols],
                     column_config=cfg, hide_index=True)
    with c2:
        st.subheader("Dez que mais desvalorizaram")
        st.dataframe(d1.sort_values(chave, ascending=True).head(10)[cols],
                     column_config=cfg, hide_index=True)

# ---------------- Pergunta 2 ----------------
st.header("2. O selado guardou valor melhor que as cartas avulsas?")
raras = ",".join(f"'{r}'" for r in RARAS)
sql2 = f"""
WITH base AS (
  SELECT x.data, p.tipo_produto, p.raridade, x.market_price * x.cotacao_aplicada AS brl
  FROM fato x JOIN prod p ON p.product_id = x.product_id
  WHERE x.market_price IS NOT NULL AND x.cotacao_aplicada IS NOT NULL
),
dia AS (
  SELECT data,
         avg(brl) FILTER (WHERE tipo_produto = 'selado') AS selado,
         sum(brl) FILTER (WHERE tipo_produto = 'carta' AND raridade IN ({raras})) AS cartas
  FROM base GROUP BY data
)
SELECT data,
       100 * selado / first(selado ORDER BY data) OVER () AS indice_selado,
       100 * cartas / first(cartas ORDER BY data) OVER () AS indice_cartas
FROM dia ORDER BY data
"""
d2 = consulta(sql2)
if d2.empty:
    st.warning("Sem dados para a pergunta 2.")
else:
    st.line_chart(d2.set_index("data")[["indice_selado", "indice_cartas"]])
    st.caption("Índice base 100 no primeiro dia com câmbio, em reais. Selado: média dos preços dos selados. "
               "Cartas: soma dos preços das cartas de raridade Double Rare em diante. "
               "A média dos selados pode variar se algum selado ficar sem preço em algum dia.")
    st.dataframe(d2, hide_index=True)


# ---------------- Pergunta 4 ----------------
st.header("4. Onde está concentrado o valor da coleção?")
sql4 = """
WITH f AS (
  SELECT x.data, x.product_id, x.acabamento, p.nome, p.raridade,
         x.market_price * x.cotacao_aplicada AS brl
  FROM fato x JOIN prod p ON p.product_id = x.product_id
  WHERE p.tipo_produto = 'carta' AND coalesce(p.raridade, '') <> 'Code Card'
    AND x.market_price IS NOT NULL AND x.cotacao_aplicada IS NOT NULL
),
u AS (SELECT * FROM f WHERE data = (SELECT max(data) FROM f))
SELECT nome, raridade, acabamento, brl FROM u
"""
d4 = consulta(sql4)
if d4.empty:
    st.warning("Sem dados para a pergunta 4.")
else:
    st.write(f"Valor total de um exemplar de cada carta (cada acabamento conta como uma linha): R$ {d4['brl'].sum():,.2f}")
    por_rar = d4.groupby("raridade", as_index=False)["brl"].sum()
    por_rar["participacao"] = por_rar["brl"] / por_rar["brl"].sum()
    por_rar = por_rar.sort_values("participacao", ascending=False)
    st.bar_chart(por_rar.set_index("raridade")["participacao"])
    st.dataframe(por_rar, hide_index=True,
                 column_config={"brl": st.column_config.NumberColumn("R$", format="%.2f"),
                                "participacao": st.column_config.NumberColumn("Participação", format="percent")})
    ordenado = d4.sort_values("brl", ascending=False).reset_index(drop=True)
    acumulado = ordenado["brl"].cumsum() / ordenado["brl"].sum()
    n80 = int((acumulado < 0.8).sum()) + 1
    st.write(f"**{n80} cartas** (de {len(ordenado)} linhas carta/acabamento) somam 80% do valor.")
    st.caption(f"Soma das participações: {por_rar['participacao'].sum():.0%}. Cartas sem preço no último dia ficam de fora.")



# ---------------- Perguntas 3 e 5 (turma) ----------------
INI, FIM = "2026-12-01", "2026-12-11"


@st.cache_data(ttl=900)
def consulta_turma(sql):
    host = os.environ["S3_ENDPOINT"].replace("https://", "")
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"""CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
      SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
      REGION '{os.environ.get("S3_REGION", "us-east-1")}', URL_STYLE 'path', USE_SSL true)""")
    s = f"s3://{B}/silver"
    opc = "union_by_name=true, filename=true, hive_partitioning=false"
    con.execute(f"""CREATE VIEW preco_t AS
      SELECT regexp_extract(filename, 'group_id=([0-9]+)', 1)::INTEGER AS gid,
             data, product_id, acabamento, avg(market_price) AS market_price
      FROM read_parquet('{s}/preco_diario/group_id=*/*/preco.parquet', {opc})
      GROUP BY ALL""")
    con.execute(f"""CREATE VIEW prod_t AS
      SELECT regexp_extract(filename, 'group_id=([0-9]+)', 1)::INTEGER AS gid, product_id,
             any_value(nome) AS nome, any_value(tipo_produto) AS tipo_produto,
             any_value(raridade) AS raridade, any_value(image_url) AS image_url
      FROM read_parquet('{s}/produto/group_id=*/produto.parquet', {opc})
      GROUP BY ALL""")
    con.execute(f"""CREATE VIEW cambio_m AS
      SELECT data, cotacao_venda FROM '{s}/cambio_diario/group_id={G}/cambio.parquet'""")
    con.execute(f"""CREATE VIEW preco_brl AS
      SELECT p.gid, p.data, p.product_id, p.acabamento, p.market_price,
             p.market_price * c.cotacao_venda AS brl
      FROM preco_t p ASOF LEFT JOIN cambio_m c ON p.data >= c.data
      WHERE p.data BETWEEN DATE '{INI}' AND DATE '{FIM}'""")
    con.execute(f"""CREATE VIEW resumo AS
      SELECT gid, count(DISTINCT data) AS dias, min(data) AS primeiro_dia, max(data) AS ultimo_dia
      FROM preco_brl GROUP BY gid""")
    con.execute(f"""CREATE VIEW elegiveis AS
      SELECT * FROM resumo WHERE dias >= 5 AND primeiro_dia = DATE '{INI}'""")
    return con.execute(sql).df()


def rotulo(gid):
    return f"{gid} (minha)" if int(gid) == int(G) else str(gid)


st.header("3. Qual coleção da turma valorizou mais no período?")
st.caption(f"Janela {INI} a {FIM}, em reais pela PTAX de venda do grupo {G} para todas as coleções. "
           "Entram coleções com preço em 01/12 e ao menos 5 dias na janela; cartas sem Code Card, "
           "só as que têm preço em todos os dias da coleção. Série curta: descreve o período, não prevê.")

resumo = consulta_turma("""
  SELECT r.gid, r.dias, r.primeiro_dia, r.ultimo_dia,
         (e.gid IS NOT NULL) AS incluida
  FROM resumo r LEFT JOIN elegiveis e USING (gid) ORDER BY r.gid""")
sql3 = """
WITH cartas AS (
  SELECT b.* FROM preco_brl b
  JOIN prod_t t ON t.gid = b.gid AND t.product_id = b.product_id
  WHERE t.tipo_produto = 'carta' AND coalesce(t.raridade, '') <> 'Code Card'
    AND b.brl IS NOT NULL AND b.gid IN (SELECT gid FROM elegiveis)
),
completas AS (
  SELECT c.gid, c.product_id, c.acabamento
  FROM cartas c JOIN elegiveis e USING (gid)
  GROUP BY c.gid, c.product_id, c.acabamento, e.dias
  HAVING count(DISTINCT c.data) = e.dias
),
valor AS (
  SELECT c.gid, c.data, sum(c.brl) AS valor, count(*) AS n_cartas
  FROM cartas c JOIN completas k USING (gid, product_id, acabamento)
  GROUP BY c.gid, c.data
)
SELECT gid, data, valor, n_cartas,
       100 * valor / first_value(valor) OVER (PARTITION BY gid ORDER BY data) AS indice
FROM valor ORDER BY gid, data
"""
d3 = consulta_turma(sql3)
ptax = consulta_turma(f"""
  SELECT data, 100 * cotacao_venda / first_value(cotacao_venda) OVER (ORDER BY data) AS indice
  FROM cambio_m WHERE data BETWEEN DATE '{INI}' AND DATE '{FIM}' ORDER BY data""")
if d3.empty:
    st.warning("Sem dados para a pergunta 3.")
else:
    d3["colecao"] = d3["gid"].map(rotulo)
    largo = d3.pivot(index="data", columns="colecao", values="indice").sort_index()
    pt = ptax.set_index("data")["indice"]
    largo["PTAX (dólar)"] = pt.reindex(largo.index.union(pt.index)).sort_index().ffill().reindex(largo.index)
    st.line_chart(largo)
    ult = d3.sort_values("data").groupby("colecao").tail(1).sort_values("indice", ascending=False)
    st.dataframe(ult[["colecao", "data", "indice", "n_cartas"]], hide_index=True,
                 column_config={"indice": st.column_config.NumberColumn("Índice no último dia", format="%.1f"),
                                "data": "Último dia", "n_cartas": "Cartas no índice"})
    st.caption("Todos os índices valem 100 em 01/12. Coleções cujo último dia é anterior a 11/12 terminam mais cedo.")
with st.expander("Coleções incluídas e excluídas"):
    resumo["situacao"] = resumo["incluida"].map({True: "incluída", False: "excluída (menos de 5 dias ou sem dado em 01/12)"})
    st.dataframe(resumo[["gid", "dias", "primeiro_dia", "ultimo_dia", "situacao"]], hide_index=True)

st.header("5. Quais cartas da turma deram mais retorno para o risco?")
st.caption("Cartas acima de US$ 5 em 01/12, em reais, com ao menos 4 retornos diários. "
           "Volatilidade = desvio-padrão dos retornos entre dias consecutivos com preço. Com poucos dias, é uma estimativa frágil.")
sql5 = """
WITH base AS (
  SELECT b.gid, b.product_id, b.acabamento, b.data, b.brl, b.market_price
  FROM preco_brl b JOIN elegiveis e USING (gid)
  JOIN prod_t t ON t.gid = b.gid AND t.product_id = b.product_id
  WHERE t.tipo_produto = 'carta' AND coalesce(t.raridade, '') <> 'Code Card' AND b.brl IS NOT NULL
),
primeiro AS (SELECT gid, product_id, acabamento, market_price AS usd_ini FROM base WHERE data = DATE '2026-12-01'),
ret AS (
  SELECT gid, product_id, acabamento, data, brl,
         brl / lag(brl) OVER (PARTITION BY gid, product_id, acabamento ORDER BY data) - 1 AS r
  FROM base
),
agg AS (
  SELECT gid, product_id, acabamento, count(r) AS n_ret, stddev_samp(r) AS volatilidade,
         arg_max(brl, data) / arg_min(brl, data) - 1 AS retorno
  FROM ret GROUP BY gid, product_id, acabamento
)
SELECT a.gid, t.nome, t.raridade, t.image_url, a.acabamento, p.usd_ini,
       a.retorno, a.volatilidade, a.n_ret
FROM agg a JOIN primeiro p USING (gid, product_id, acabamento)
JOIN prod_t t ON t.gid = a.gid AND t.product_id = a.product_id
WHERE p.usd_ini > 5 AND a.n_ret >= 4 AND a.volatilidade IS NOT NULL
"""
d5 = consulta_turma(sql5)
if d5.empty:
    st.warning("Sem dados para a pergunta 5.")
else:
    d5["colecao"] = d5["gid"].map(rotulo)
    st.write(f"{len(d5)} cartas.")
    st.scatter_chart(d5, x="volatilidade", y="retorno", color="colecao")
    d5["retorno_por_risco"] = d5["retorno"] / d5["volatilidade"].where(d5["volatilidade"] > 0)
    topo = d5.sort_values("retorno_por_risco", ascending=False).head(15)
    st.subheader("Quinze com maior retorno por unidade de risco")
    st.dataframe(topo[["image_url", "colecao", "nome", "raridade", "acabamento",
                       "usd_ini", "retorno", "volatilidade", "retorno_por_risco"]], hide_index=True,
                 column_config={"image_url": st.column_config.ImageColumn("Imagem"),
                                "usd_ini": st.column_config.NumberColumn("US$ em 01/12", format="%.2f"),
                                "retorno": st.column_config.NumberColumn("Retorno", format="percent"),
                                "volatilidade": st.column_config.NumberColumn("Volatilidade", format="percent"),
                                "retorno_por_risco": st.column_config.NumberColumn("Retorno/risco", format="%.2f")})



# ---------------- Desafio da carteira ----------------
st.header("Desafio: R$ 1.000 em cartas, selado, dólar ou CDI")
st.caption("Compra em 01/12 pela PTAX de venda, avaliação diária pelo valor de liquidação "
           "(preço × (1 − taxa) × PTAX de compra, mais caixa rendendo CDI). Janela de 01/12 a 11/12: "
           "descreve o período, não prevê o futuro. O CDI da série só vai até 10/12.")
cart = consulta(f"SELECT * FROM 's3://{B}/gold_turma/carteira/group_id={G}/carteira.parquet'")
taxa_sel = st.radio("Taxa de venda:", [0.15, 0.0], format_func=lambda t: f"{t:.0%}", horizontal=True)
c = cart[cart["taxa_venda"] == taxa_sel].sort_values("data")
st.line_chart(c.pivot(index="data", columns="carteira", values="valor_brl"))

linhas = []
cdi_final = c[c["carteira"] == "cdi"].iloc[-1]["retorno_acumulado"]
for nome, g in c.groupby("carteira"):
    v = g["valor_brl"].reset_index(drop=True)
    linhas.append({"carteira": nome,
                   "retorno": g.iloc[-1]["retorno_acumulado"],
                   "excesso_sobre_cdi": g.iloc[-1]["retorno_acumulado"] - cdi_final,
                   "perda_maxima": float(((v.cummax() - v) / v.cummax()).max())})
st.dataframe(linhas, hide_index=True,
             column_config={"retorno": st.column_config.NumberColumn("Retorno acumulado", format="percent"),
                            "excesso_sobre_cdi": st.column_config.NumberColumn("Excesso sobre o CDI", format="percent"),
                            "perda_maxima": st.column_config.NumberColumn("Perda máxima", format="percent")})
st.caption("`cesta_raras`: pela regra literal (R$ 100 em cada uma das 10 cartas mais caras) nenhuma carta é comprada, "
           "então a carteira fica em caixa e rende igual ao CDI. Dias com preço carregado (último preço observado): "
           "selado 1, propria 1. O placar da turma não foi implementado.")