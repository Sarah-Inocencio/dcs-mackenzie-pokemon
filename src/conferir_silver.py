import os, duckdb
from dotenv import load_dotenv

load_dotenv(".env")
con = duckdb.connect()
con.sql("INSTALL httpfs; LOAD httpfs;")
host = os.environ["S3_ENDPOINT"].replace("https://", "")
con.sql(f"""
CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
  SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
  REGION '{os.environ.get("S3_REGION", "us-east-1")}', URL_STYLE 'path', USE_SSL true)
""")
B = os.environ["S3_BUCKET"]
G = os.environ["GROUP_ID"]

def ver(titulo, sql):
    print("\n==", titulo)
    print(con.sql(sql))

ver("produto: carta x selado", f"SELECT tipo_produto, count(*) n FROM 's3://{B}/silver/produto/group_id={G}/produto.parquet' GROUP BY 1")
ver("preco_diario: dias e linhas", f"SELECT data, count(*) n, count(market_price) com_preco FROM 's3://{B}/silver/preco_diario/group_id={G}/*/preco.parquet' GROUP BY 1 ORDER BY 1")
ver("cambio_diario", f"SELECT data, cotacao_compra, cotacao_venda FROM 's3://{B}/silver/cambio_diario/group_id={G}/cambio.parquet' ORDER BY 1")
ver("cdi_diario", f"SELECT count(*) n, min(data), max(data) FROM 's3://{B}/silver/cdi_diario/group_id={G}/cdi.parquet'")
ver("tipos do preco_diario", f"DESCRIBE SELECT * FROM 's3://{B}/silver/preco_diario/group_id={G}/*/preco.parquet'")