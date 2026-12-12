import os, duckdb
from dotenv import load_dotenv

load_dotenv(".env")
B = os.environ["S3_BUCKET"]; G = os.environ["GROUP_ID"]
host = os.environ["S3_ENDPOINT"].replace("https://", "")
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"""CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
  SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
  REGION 'us-east-1', URL_STYLE 'path', USE_SSL true)""")
g = f"s3://{B}/gold/group_id={G}"
print(con.execute(f"""
SELECT p.nome, f.acabamento, f.market_price
FROM '{g}/fato_preco_diario.parquet' f
JOIN '{g}/dim_produto.parquet' p USING (product_id)
WHERE p.tipo_produto = 'selado' AND f.data = DATE '2026-12-01'
ORDER BY f.market_price DESC NULLS LAST
""").df().to_string())