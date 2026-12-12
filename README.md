# Cartas Pokémon como Ativo de Coleção

Projeto individual de Data Collection and Storage (MBA Engenharia de Dados).

**Coleção escolhida:** 30C · 30th Celebration (group_id 24722, lançada em 16/09/2026)
**Responsável:** Sarah

## O que existe

- **Coleta diária** (GitHub Actions, 18h de Brasília): TCGCSV, PTAX e CDI gravados em `raw/` no bucket `tcg` do RustFS da turma. O gravador não sobrescreve.
- **Silver** em Parquet no contrato comum, validada com Pydantic, com quarentena.
- **Gold** em esquema estrela no DuckDB (`fato_preco_diario`, `fato_cambio_diario`, `dim_produto`, `dim_colecao`, `dim_data`, `dim_acabamento`), com conversão para reais por `ASOF JOIN`.
- **Dashboard** em Streamlit com as perguntas 1 e 2.
- Estado de cada requisito: `docs/rastreabilidade.md`.

## Como rodar

```bash
git clone https://github.com/Sarah-Inocencio/dcs-mackenzie-pokemon
cd dcs-mackenzie-pokemon
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # preencha S3_ACCESS_KEY e S3_SECRET_KEY (enviados pelo professor)
python src/coletar.py       # coleta do dia (não sobrescreve se já existir)
python src/reprocessar.py   # reconstrói silver e gold a partir do bruto
python -m pytest -q         # testes
streamlit run dashboard/app.py
```

## Série bruta

12 dias coletados entre 29/11/2026 e 12/12/2026 (ver lacunas).

## Lacunas na série

- 30/11/2026: sem coleta (motivo não identificado).
- 07/12/2026: sem coleta (motivo não identificado).
- Em 29/11 o servidor da turma ficou fora do ar por algumas horas; a coleta do dia foi gravada depois, no mesmo dia.
- A PTAX diária (`raw/bcb_ptax/`) veio vazia na maior parte dos dias úteis. Em 12/12/2026 foi gravada, em chave separada, a PTAX do período 29/11 a 12/12 (`raw/bcb_ptax_periodo/`), baixada do Banco Central na mesma data. A silver usa essa chave para o câmbio.
- 29/11 não tem câmbio anterior (domingo), então seus preços em reais ficam nulos.
- Nenhum dia foi preenchido com dado inventado.

## Não implementado

Perguntas 3, 4 e 5 e desafio da carteira.