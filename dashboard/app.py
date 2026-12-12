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