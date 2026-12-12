import io, math, os
from datetime import date

import boto3
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from botocore.config import Config
from dotenv import load_dotenv

ORCAMENTO = 1000.0
INICIO, FIM = date(2026, 12, 1), date(2026, 12, 11)


# ---------- funcoes puras (testadas) ----------
def comprar(orcamento, preco_usd, ptax_venda):
    custo = preco_usd * ptax_venda
    if custo <= 0:
        return 0, orcamento
    un = math.floor(orcamento / custo)
    return un, orcamento - un * custo


def valor_liquidacao(unidades, preco_usd, taxa, ptax_compra, caixa):
    return unidades * preco_usd * (1 - taxa) * ptax_compra + caixa


def rende_caixa(caixa, cdi_dia_pct):
    return caixa * (1 + cdi_dia_pct / 100)


def escolher_selado(selados, ptax_venda, orcamento):
    cabem = [(c, p) for c, p in selados if p * ptax_venda <= orcamento]
    return max(cabem, key=lambda x: x[1])[0] if cabem else None


def escolher_cesta(cartas, n=10):
    return [c for c, _ in sorted(cartas, key=lambda x: -x[1])[:n]]


def escolher_propria(cartas, n=5, piso=5.0):
    acima = [(c, p) for c, p in cartas if p > piso]
    return [c for c, _ in sorted(acima, key=lambda x: x[1])[:n]]


def perda_maxima(valores):
    pico, pior = valores[0], 0.0
    for v in valores:
        pico = max(pico, v)
        pior = max(pior, (pico - v) / pico)
    return pior


def simular(posicoes, caixa0, dias, precos, cambio, taxa):
    """posicoes: [(chave, unidades)]. precos: {chave: {data: preco_usd}}.
    cambio: {data: (ptax_compra, ptax_venda, cdi_dia_pct)}.
    Devolve [(data, valor_brl, usou_preco_carregado)]."""
    caixa = caixa0
    ultimo = {}
    saida = []
    for i, d in enumerate(dias):
        compra, _, cdi = cambio[d]
        if i > 0:
            caixa = rende_caixa(caixa, cdi)
        carregado = False
        total_posicoes = 0.0
        for chave, un in posicoes:
            p = precos.get(chave, {}).get(d)
            if p is None:
                carregado = True
                p = ultimo[chave]
            else:
                ultimo[chave] = p
            total_posicoes += valor_liquidacao(un, p, taxa, compra, 0.0)
        saida.append((d, total_posicoes + caixa, carregado))
    return saida


# ---------- leitura do lake e montagem ----------
def montar():
    load_dotenv(".env")
    B, G = os.environ["S3_BUCKET"], os.environ["GROUP_ID"]
    host = os.environ["S3_ENDPOINT"].replace("https://", "")
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"""CREATE SECRET lake (TYPE S3, KEY_ID '{os.environ["S3_ACCESS_KEY"]}',
      SECRET '{os.environ["S3_SECRET_KEY"]}', ENDPOINT '{host}',
      REGION '{os.environ.get("S3_REGION", "us-east-1")}', URL_STYLE 'path', USE_SSL true)""")
    g = f"s3://{B}/gold/group_id={G}"

    cambio = {}
    for d, c, v, cdi in con.execute(f"""SELECT data, cotacao_compra, cotacao_venda, cdi_dia
        FROM '{g}/fato_cambio_diario.parquet'
        WHERE data BETWEEN DATE '{INICIO}' AND DATE '{FIM}' ORDER BY data""").fetchall():
        cambio[d] = (c, v, cdi)
    dias = sorted(cambio)

    linhas = con.execute(f"""SELECT f.data, f.product_id, f.acabamento, f.market_price,
        p.tipo_produto, coalesce(p.raridade, '') AS raridade, p.nome
        FROM '{g}/fato_preco_diario.parquet' f
        JOIN '{g}/dim_produto.parquet' p USING (product_id)
        WHERE f.market_price IS NOT NULL
          AND f.data BETWEEN DATE '{INICIO}' AND DATE '{FIM}'""").fetchall()
    precos, tipo, nomes = {}, {}, {}
    for data, pid, acab, preco, tp, rar, nome in linhas:
        chave = (pid, acab)
        precos.setdefault(chave, {})[data] = preco
        tipo[chave] = (tp, rar)
        nomes[chave] = nome

    d0 = dias[0]
    compra0, venda0, _ = cambio[d0]
    dia1 = {c: p[d0] for c, p in precos.items() if d0 in p}
    cartas1 = [(c, p) for c, p in dia1.items() if tipo[c][0] == "carta" and tipo[c][1] != "Code Card"]
    selados1 = [(c, p) for c, p in dia1.items() if tipo[c][0] == "selado"]

    # composicoes (so com precos do primeiro dia)
    posicoes = {}
    caixas = {}
    s = escolher_selado(selados1, venda0, ORCAMENTO)
    if s is not None:
        un, sobra = comprar(ORCAMENTO, dia1[s], venda0)
        posicoes["selado"], caixas["selado"] = [(s, un)], sobra
        print("selado:", nomes[s], "| unidades:", un, "| sobra R$", round(sobra, 2))
    else:
        posicoes["selado"], caixas["selado"] = [], ORCAMENTO
        print("selado: nenhum selado cabe no orcamento; carteira 100% em caixa")

    pos, sobra = [], 0.0
    for c in escolher_cesta(cartas1, 10):
        un, resto = comprar(ORCAMENTO / 10, dia1[c], venda0)
        sobra += resto
        if un > 0:
            pos.append((c, un))
    posicoes["cesta_raras"], caixas["cesta_raras"] = pos, sobra
    print("cesta_raras: cartas compradas:", len(pos), "de 10 | sobra R$", round(sobra, 2))

    escolhidas = escolher_propria(cartas1, 5, 5.0)
    pos, sobra = [], 0.0
    for c in escolhidas:
        un, resto = comprar(ORCAMENTO / len(escolhidas), dia1[c], venda0)
        sobra += resto
        if un > 0:
            pos.append((c, un))
    posicoes["propria"], caixas["propria"] = pos, sobra
    print("propria: cartas compradas:", len(pos), "de", len(escolhidas), "| sobra R$", round(sobra, 2))

    usd0 = ORCAMENTO / venda0
    resultados = []
    for taxa in (0.15, 0.0):
        series = {}
        for nome in ("selado", "cesta_raras", "propria"):
            series[nome] = simular(posicoes[nome], caixas[nome], dias, precos, cambio, taxa)
        series["cdi"] = simular([], ORCAMENTO, dias, {}, cambio, 0.0)
        series["dolar"] = [(d, usd0 * cambio[d][0], False) for d in dias]
        for nome, serie in series.items():
            for d, v, carregado in serie:
                resultados.append((d, nome, v, v / ORCAMENTO - 1, taxa, carregado))

    # resumo
    for taxa in (0.15, 0.0):
        print(f"\n== taxa de venda {taxa:.0%}")
        cdi_ret = [r[3] for r in resultados if r[1] == "cdi" and r[4] == taxa][-1]
        for nome in ("selado", "cesta_raras", "propria", "dolar", "cdi"):
            rs = [r for r in resultados if r[1] == nome and r[4] == taxa]
            vals = [r[2] for r in rs]
            print(f"{nome:12s} retorno {rs[-1][3]:+.2%} | excesso sobre CDI {rs[-1][3] - cdi_ret:+.2%} | "
                  f"perda maxima {perda_maxima(vals):.2%} | dias com preco carregado {sum(r[5] for r in rs)}")

    # grava no contrato da turma
    schema = pa.schema([("data", pa.date32()), ("group_id", pa.int32()), ("carteira", pa.string()),
                        ("valor_brl", pa.float64()), ("retorno_acumulado", pa.float64()),
                        ("taxa_venda", pa.float64())])
    linhas_pq = [dict(data=r[0], group_id=int(G), carteira=r[1], valor_brl=r[2],
                      retorno_acumulado=r[3], taxa_venda=r[4]) for r in resultados]
    buf = io.BytesIO()
    pq.write_table(pa.Table.from_pylist(linhas_pq, schema=schema), buf)
    s3 = boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"],
        aws_access_key_id=os.environ["S3_ACCESS_KEY"], aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        region_name=os.environ.get("S3_REGION", "us-east-1"),
        config=Config(s3={"addressing_style": "path"}))
    chave = f"gold_turma/carteira/group_id={G}/carteira.parquet"
    s3.put_object(Bucket=B, Key=chave, Body=buf.getvalue())
    print("\ngravado:", chave, len(linhas_pq), "linhas")


if __name__ == "__main__":
    montar()