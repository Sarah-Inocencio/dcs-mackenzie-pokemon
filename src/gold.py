import os
from datetime import date
from typing import Optional

import duckdb
from dotenv import load_dotenv


def cambio_aplicavel(dia: date, cambios: dict) -> Optional[tuple]:
    """Devolve (data_ptax, cotacao) da PTAX do proprio dia ou do dia util
    anterior mais proximo. Nunca usa data posterior. Sem anterior, None."""
    anteriores = [d for d in cambios if d <= dia]
    if not anteriores:
        return None
    d = max(anteriores)
    return d, cambios[d]


def montar_gold():
    load_dotenv(".env")
    B = os.environ["S3_BUCKET"]
    G = os.environ["GROUP_ID"]
    host = os.environ["S3_ENDPOINT"].replace("https://", "")

    con = duckdb.connect()
    con.sql("INSTALL httpfs; LOAD httpfs;")
    con.sql(f"""CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
      SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
      REGION '{os.environ.get("S3_REGION", "us-east-1")}', URL_STYLE 'path', USE_SSL true)""")

    s = f"s3://{B}/silver"
    con.sql(f"CREATE VIEW preco AS SELECT * FROM '{s}/preco_diario/group_id={G}/*/preco.parquet'")
    con.sql(f"CREATE VIEW cambio AS SELECT * FROM '{s}/cambio_diario/group_id={G}/cambio.parquet'")
    con.sql(f"CREATE VIEW cdi AS SELECT * FROM '{s}/cdi_diario/group_id={G}/cdi.parquet'")
    con.sql(f"CREATE VIEW produto AS SELECT * FROM '{s}/produto/group_id={G}/produto.parquet'")
    con.sql(f"CREATE VIEW colecao AS SELECT * FROM '{s}/colecao/group_id={G}/colecao.parquet'")

    con.sql("""
    CREATE TABLE fato_preco_diario AS
    SELECT p.data, p.product_id, p.group_id, p.acabamento,
           p.market_price, p.low_price, p.mid_price, p.high_price,
           c.data AS data_ptax,
           c.cotacao_venda AS cotacao_aplicada,
           p.market_price * c.cotacao_venda AS market_price_brl
    FROM preco p
    ASOF LEFT JOIN cambio c ON p.data >= c.data
    """)
    con.sql("""CREATE TABLE dim_produto AS
      SELECT product_id, nome, tipo_produto, raridade, numero, image_url, url FROM produto""")
    con.sql("""CREATE TABLE dim_colecao AS
      SELECT group_id, nome, sigla,
             CASE WHEN nome LIKE 'ME%' THEN 'Mega Evolution' ELSE 'Scarlet & Violet' END AS serie,
             data_lancamento, responsavel FROM colecao""")
    con.sql("""CREATE TABLE dim_data AS
      SELECT DISTINCT data, dayname(data) AS dia_semana,
             weekofyear(data) AS semana, month(data) AS mes FROM preco""")
    con.sql("CREATE TABLE dim_acabamento AS SELECT DISTINCT acabamento FROM preco")

    con.sql("""
    CREATE TABLE fato_cambio_diario AS
    WITH dias AS (
        SELECT unnest(generate_series(DATE '2026-11-29', DATE '2026-12-12', INTERVAL 1 DAY))::DATE AS data
    )
    SELECT d.data,
           c.data AS data_ptax,
           c.cotacao_compra, c.cotacao_venda,
           COALESCE(i.taxa_dia, 0) AS cdi_dia
    FROM dias d
    ASOF LEFT JOIN cambio c ON d.data >= c.data
    LEFT JOIN cdi i ON i.data = d.data
    """)

    tabelas = ["fato_preco_diario", "dim_produto", "dim_colecao",
               "dim_data", "dim_acabamento", "fato_cambio_diario"]
    for t in tabelas:
        con.execute(f"COPY {t} TO 's3://{B}/gold/group_id={G}/{t}.parquet' (FORMAT PARQUET)").fetchall()
        n = con.execute(f"SELECT count(*) FROM {t}").fetchall()[0][0]
        print("gold:", t, n, "linhas")

    print("\nsem cambio anterior (esperado so 29/11 e o produto sem preco de 02/12):")
    print(con.sql("SELECT data, count(*) n FROM fato_preco_diario WHERE market_price_brl IS NULL GROUP BY 1 ORDER BY 1"))


if __name__ == "__main__":
    montar_gold()