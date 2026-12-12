import io, os, json, sys, datetime as dt
import boto3, pyarrow as pa, pyarrow.parquet as pq
from botocore.config import Config
from dotenv import load_dotenv
from pydantic import ValidationError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.modelos import (Colecao, Produto, PrecoDiario, CambioDiario,
                         CdiDiario, tipo_do_produto)

load_dotenv(".env")
GID = os.environ["GROUP_ID"]
B = os.environ["S3_BUCKET"]
s3 = boto3.client("s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
    region_name=os.environ.get("S3_REGION", "us-east-1"),
    config=Config(s3={"addressing_style": "path"},
                  retries={"max_attempts": 5, "mode": "standard"}))

quarentena = []


def ler(chave):
    return json.loads(s3.get_object(Bucket=B, Key=chave)["Body"].read())


def dias_de(fonte):
    r = s3.list_objects_v2(Bucket=B, Prefix=f"raw/{fonte}/group_id={GID}/", Delimiter="/")
    return sorted(p["Prefix"].split("data=")[1].strip("/") for p in r.get("CommonPrefixes", []))


def validar(modelo, dados, origem):
    try:
        return modelo(**dados).model_dump()
    except ValidationError as e:
        quarentena.append({"origem": origem, "motivo": str(e)[:300], "dado": str(dados)[:300]})
        return None


def datahora(s):
    for f in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, f)
        except ValueError:
            pass
    raise ValueError(s)

def gravar_parquet(linhas, schema, chave):
    tabela = pa.Table.from_pylist(linhas, schema=schema).cast(schema)
    buf = io.BytesIO()
    pq.write_table(tabela, buf)
    s3.put_object(Bucket=B, Key=chave, Body=buf.getvalue())
    print("silver:", chave, len(linhas), "linhas")

S_COLECAO = pa.schema([("group_id", pa.int32()), ("nome", pa.string()), ("sigla", pa.string()),
                       ("data_lancamento", pa.date32()), ("responsavel", pa.string())])
S_PRODUTO = pa.schema([("product_id", pa.int32()), ("group_id", pa.int32()), ("nome", pa.string()),
                       ("tipo_produto", pa.string()), ("raridade", pa.string()), ("numero", pa.string()),
                       ("image_url", pa.string()), ("url", pa.string())])
S_PRECO = pa.schema([("data", pa.date32()), ("product_id", pa.int32()), ("group_id", pa.int32()),
                     ("acabamento", pa.string()), ("market_price", pa.float64()),
                     ("low_price", pa.float64()), ("mid_price", pa.float64()),
                     ("high_price", pa.float64()), ("moeda", pa.string()),
                     ("fonte", pa.string()), ("chave_raw", pa.string())])
S_CAMBIO = pa.schema([("data", pa.date32()), ("cotacao_compra", pa.float64()),
                      ("cotacao_venda", pa.float64()), ("data_hora_cotacao", pa.timestamp("us")),
                      ("boletim", pa.string()), ("chave_raw", pa.string())])
S_CDI = pa.schema([("data", pa.date32()), ("taxa_dia", pa.float64()), ("chave_raw", pa.string())])

# ---------- colecao ----------
col = validar(Colecao, dict(group_id=int(GID), nome="ME: 30th Celebration", sigla="30C",
                            data_lancamento=dt.date(2026, 9, 16), responsavel="Sarah"), "colecao")
gravar_parquet([col], S_COLECAO, f"silver/colecao/group_id={GID}/colecao.parquet")

# ---------- produto (versao do dia mais recente) ----------
dias = dias_de("tcgplayer")
ultimo = dias[-1]
prods = ler(f"raw/tcgplayer/group_id={GID}/data={ultimo}/products.json")["results"]
linhas_prod = []
for p in prods:
    ext = {e["name"]: e["value"] for e in p.get("extendedData", [])}
    raridade = ext.get("Rarity")
    d = dict(product_id=p["productId"], group_id=p["groupId"], nome=p["name"],
             tipo_produto=tipo_do_produto(raridade), raridade=raridade,
             numero=ext.get("Number"), image_url=p.get("imageUrl"), url=p.get("url"))
    v = validar(Produto, d, f"produto {p.get('productId')}")
    if v:
        linhas_prod.append(v)
gravar_parquet(linhas_prod, S_PRODUTO, f"silver/produto/group_id={GID}/produto.parquet")

# ---------- preco_diario (um arquivo por dia) ----------
for dia in dias:
    chave_raw = f"raw/tcgplayer/group_id={GID}/data={dia}/prices.json"
    linhas = []
    for r in ler(chave_raw)["results"]:
        d = dict(data=dt.date.fromisoformat(dia), product_id=r["productId"], group_id=int(GID),
                 acabamento=r["subTypeName"], market_price=r.get("marketPrice"),
                 low_price=r.get("lowPrice"), mid_price=r.get("midPrice"),
                 high_price=r.get("highPrice"), chave_raw=chave_raw)
        v = validar(PrecoDiario, d, f"preco {dia} {r.get('productId')}")
        if v:
            linhas.append(v)
    gravar_parquet(linhas, S_PRECO, f"silver/preco_diario/group_id={GID}/data={dia}/preco.parquet")

# ---------- cambio_diario (PTAX do periodo, so Fechamento) ----------
dias_ptax = dias_de("bcb_ptax_periodo")
chave_ptax = f"raw/bcb_ptax_periodo/group_id={GID}/data={dias_ptax[-1]}/cotacao_periodo.json"
por_dia = {}
for b in ler(chave_ptax).get("value", []):
    if b["tipoBoletim"] not in ("Fechamento", "Fechamento PTAX"):
        continue
    h = datahora(b["dataHoraCotacao"])
    d = dict(data=h.date(), cotacao_compra=b["cotacaoCompra"], cotacao_venda=b["cotacaoVenda"],
             data_hora_cotacao=h, boletim="Fechamento", chave_raw=chave_ptax)
    v = validar(CambioDiario, d, f"cambio {h.date()}")
    if v:
        por_dia[v["data"]] = v
gravar_parquet([por_dia[k] for k in sorted(por_dia)], S_CAMBIO,
               f"silver/cambio_diario/group_id={GID}/cambio.parquet")

# ---------- cdi_diario (uma linha por data, leitura mais recente vence) ----------
cdi = {}
for dia in dias_de("bcb_cdi"):
    chave = f"raw/bcb_cdi/group_id={GID}/data={dia}/cdi.json"
    for r in ler(chave):
        data = dt.datetime.strptime(r["data"], "%d/%m/%Y").date()
        v = validar(CdiDiario, dict(data=data, taxa_dia=float(r["valor"]), chave_raw=chave), f"cdi {data}")
        if v:
            cdi[data] = v
gravar_parquet([cdi[k] for k in sorted(cdi)], S_CDI, f"silver/cdi_diario/group_id={GID}/cdi.parquet")

# ---------- quarentena ----------
print("registros em quarentena:", len(quarentena))
if quarentena:
    hoje = dt.date.today().isoformat()
    corpo = "\n".join(json.dumps(q, ensure_ascii=False) for q in quarentena).encode()
    s3.put_object(Bucket=B, Key=f"quarentena/group_id={GID}/data={hoje}/silver.jsonl", Body=corpo)