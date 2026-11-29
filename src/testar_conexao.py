import os, boto3
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv(".env")
s3 = boto3.client("s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
    region_name=os.environ.get("S3_REGION", "us-east-1"),
    config=Config(s3={"addressing_style": "path"}))

r = s3.list_objects_v2(Bucket=os.environ["S3_BUCKET"], Prefix="raw/tcgplayer/", Delimiter="/")
print("conexão ok")
print("coleções já existentes:", [p["Prefix"] for p in r.get("CommonPrefixes", [])])
