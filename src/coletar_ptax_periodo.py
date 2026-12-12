import os, time, datetime as dt
from zoneinfo import ZoneInfo
import requests, boto3
from botocore.exceptions import ClientError
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv(".env")
UA = {"User-Agent": "colecao-30c/1.0 (+https://github.com/Sarah-Inocencio/dcs-mackenzie-pokemon)"}
GID = os.environ["GROUP_ID"]
BUCKET = os.environ["S3_BUCKET"]
hoje = dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date()

s3 = boto3.client("s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
    region_name=os.environ.get("S3_REGION", "us-east-1"),
    config=Config(s3={"addressing_style": "path"},
                  retries={"max_attempts": 5, "mode": "standard"}))

url = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
       "CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@di,dataFinalCotacao=@df)"
       "?@moeda='USD'&@di='11-29-2026'&@df='12-12-2026'&$format=json")

chave = f"raw/bcb_ptax_periodo/group_id={GID}/data={hoje.isoformat()}/cotacao_periodo.json"

try:
    s3.head_object(Bucket=BUCKET, Key=chave)
    print("já existe, pulando:", chave)
except ClientError as e:
    if e.response["Error"]["Code"] not in ("404", "NoSuchKey", "NotFound"):
        raise
    r = requests.get(url, headers=UA, timeout=(5, 30))
    r.raise_for_status()
    s3.put_object(Bucket=BUCKET, Key=chave, Body=r.content)
    print("gravado:", chave, len(r.content), "bytes")