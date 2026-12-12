import os, json, boto3
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv(".env")
s3 = boto3.client("s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
    region_name=os.environ.get("S3_REGION", "us-east-1"),
    config=Config(s3={"addressing_style": "path"}))

GID = os.environ["GROUP_ID"]
B = os.environ["S3_BUCKET"]

def ler(chave):
    return json.loads(s3.get_object(Bucket=B, Key=chave)["Body"].read())

r = s3.list_objects_v2(Bucket=B, Prefix=f"raw/bcb_ptax/group_id={GID}/", Delimiter="/")
dias = sorted(p["Prefix"].split("data=")[1].strip("/") for p in r.get("CommonPrefixes", []))

print("PTAX por dia (boletins | tipos):")
ultimo_com_dado = None
for dia in dias:
    v = ler(f"raw/bcb_ptax/group_id={GID}/data={dia}/cotacao.json").get("value", [])
    tipos = sorted({x.get("tipoBoletim") for x in v})
    print(dia, len(v), tipos)
    if v:
        ultimo_com_dado = (dia, v[-1])

if ultimo_com_dado:
    print("\nExemplo de boletim (", ultimo_com_dado[0], "):")
    print(json.dumps(ultimo_com_dado[1], indent=1, ensure_ascii=False))

dia = dias[-1]
p = ler(f"raw/tcgplayer/group_id={GID}/data={dia}/products.json")
print("\nPRODUCTS chaves do topo:", list(p.keys()))
res = p.get("results", [])
print("quantidade:", len(res))
print(json.dumps(res[0], indent=1, ensure_ascii=False)[:1500])

pr = ler(f"raw/tcgplayer/group_id={GID}/data={dia}/prices.json")
print("\nPRICES chaves do topo:", list(pr.keys()))
res2 = pr.get("results", [])
print("quantidade:", len(res2))
print(json.dumps(res2[0], indent=1, ensure_ascii=False))

d = ler(f"raw/bcb_cdi/group_id={GID}/data={dia}/cdi.json")
print("\nCDI (últimas linhas):", d[-3:])