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

def existe(chave):
    try:
        s3.head_object(Bucket=BUCKET, Key=chave)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise

def baixar(url):
    for tentativa in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=(5, 20))
            if r.status_code == 200:
                return r.content
            if r.status_code in (408, 429) or r.status_code >= 500:
                time.sleep(min(30, 2 ** tentativa))
                continue
            raise RuntimeError(f"erro {r.status_code} em {url}")
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(min(30, 2 ** tentativa))
    raise RuntimeError(f"esgotou as tentativas: {url}")

def gravar(chave, corpo):
    if existe(chave):
        print("já existe, pulando:", chave)
        return
    s3.put_object(Bucket=BUCKET, Key=chave, Body=corpo)
    print("gravado:", chave, len(corpo), "bytes")

d = f"data={hoje.isoformat()}"
mm_dd_aaaa = hoje.strftime("%m-%d-%Y")
inicio_cdi = (hoje - dt.timedelta(days=7)).strftime("%d/%m/%Y")
fim_cdi = hoje.strftime("%d/%m/%Y")

fontes = [
    (f"raw/tcgplayer/group_id={GID}/{d}/products.json",
     f"https://tcgcsv.com/tcgplayer/3/{GID}/products"),
    (f"raw/tcgplayer/group_id={GID}/{d}/prices.json",
     f"https://tcgcsv.com/tcgplayer/3/{GID}/prices"),
    (f"raw/bcb_ptax/group_id={GID}/{d}/cotacao.json",
     "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
     "CotacaoMoedaDia(moeda=@moeda,dataCotacao=@dataCotacao)"
     f"?@moeda='USD'&@dataCotacao='{mm_dd_aaaa}'&$format=json"),
    (f"raw/bcb_cdi/group_id={GID}/{d}/cdi.json",
     "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados?formato=json"
     f"&dataInicial={inicio_cdi}&dataFinal={fim_cdi}"),
]

for chave, url in fontes:
    gravar(chave, baixar(url))
    time.sleep(0.2)
print("coleta concluída para", hoje)