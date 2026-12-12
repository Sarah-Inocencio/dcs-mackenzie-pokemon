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

def dias_de(fonte):
    r = s3.list_objects_v2(Bucket=B, Prefix=f"raw/{fonte}/group_id={GID}/", Delimiter="/")
    return sorted(p["Prefix"].split("data=")[1].strip("/") for p in r.get("CommonPrefixes", []))

for fonte in ["tcgplayer", "bcb_ptax", "bcb_cdi"]:
    d = dias_de(fonte)
    print(fonte, len(d), "dias:", d)

dia = dias_de("tcgplayer")[-1]
prods = ler(f"raw/tcgplayer/group_id={GID}/data={dia}/products.json")["results"]
precos = ler(f"raw/tcgplayer/group_id={GID}/data={dia}/prices.json")["results"]

def ext(x):
    return {e["name"]: str(e["value"])[:40] for e in x.get("extendedData", [])}

cartas = [x for x in prods if "Rarity" in ext(x)]
outros = [x for x in prods if "Rarity" not in ext(x)]
print("\ncom Rarity:", len(cartas), "| sem Rarity:", len(outros))
print("exemplo de carta:", cartas[0]["name"], ext(cartas[0]))
print("alguns sem Rarity:", [x["name"] for x in outros[:8]])
print("raridades:", sorted({ext(x)["Rarity"] for x in cartas}))

print("\nsubTypeName:", sorted({p["subTypeName"] for p in precos}))
print("marketPrice nulo:", sum(1 for p in precos if p["marketPrice"] is None))
ids_preco = {p["productId"] for p in precos}
print("produtos sem preco:", [x["name"] for x in prods if x["productId"] not in ids_preco])