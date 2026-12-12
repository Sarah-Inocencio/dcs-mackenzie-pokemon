import os, boto3, duckdb
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv(".env")
B = os.environ["S3_BUCKET"]
s3 = boto3.client("s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
    region_name=os.environ.get("S3_REGION", "us-east-1"),
    config=Config(s3={"addressing_style": "path"}))

host = os.environ["S3_ENDPOINT"].replace("https://", "")
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"""CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
  SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
  REGION 'us-east-1', URL_STYLE 'path', USE_SSL true)""")


def grupos(tabela):
    r = s3.list_objects_v2(Bucket=B, Prefix=f"silver/{tabela}/", Delimiter="/")
    return sorted(p["Prefix"].split("group_id=")[1].strip("/") for p in r.get("CommonPrefixes", []))


for tabela, padrao in [("preco_diario", "*/preco.parquet"), ("produto", "produto.parquet"),
                       ("cambio_diario", "cambio.parquet")]:
    print(f"\n=== silver/{tabela}")
    for g in grupos(tabela):
        url = f"s3://{B}/silver/{tabela}/group_id={g}/{padrao}"
        try:
            cols = con.execute(f"DESCRIBE SELECT * FROM '{url}'").fetchall()
            esquema = ", ".join(f"{c[0]}:{c[1]}" for c in cols)
            if tabela == "preco_diario":
                n, d0, d1, nd = con.execute(
                    f"SELECT count(*), min(data), max(data), count(DISTINCT data) FROM '{url}'").fetchall()[0]
                print(f"group {g}: {n} linhas, {nd} dias, {d0} a {d1}")
            else:
                n = con.execute(f"SELECT count(*) FROM '{url}'").fetchall()[0][0]
                print(f"group {g}: {n} linhas")
            print("   ", esquema)
        except Exception as e:
            print(f"group {g}: ERRO {str(e)[:120]}")