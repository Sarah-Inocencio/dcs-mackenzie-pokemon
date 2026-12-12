# Cartas Pokémon como Ativo de Coleção

Projeto individual de Data Collection and Storage (MBA Engenharia de Dados).

**Coleção escolhida:** 30C · 30th Celebration (group_id 24722, lançada em 16/09/2026)

## Coleta

- Fontes: TCGCSV (produtos e preços), PTAX do Banco Central e CDI (SGS série 12).
- Destino: bucket `tcg` do RustFS da turma, em `raw/tcgplayer/`, `raw/bcb_ptax/` e `raw/bcb_cdi/`, partição `group_id=24722/data=AAAA-MM-DD/`.
- Agendamento: GitHub Actions (`.github/workflows/coleta.yml`), todo dia às 18h de Brasília.
- O gravador não sobrescreve: se a chave do dia já existe, ele pula.
- Série bruta: de 29/11/2026 a 12/12/2026.

## Como rodar a coleta

1. Copie `.env.example` para `.env` e preencha usuário e senha da turma (o `.env` nunca vai para o Git).
2. `python3 -m venv .venv && source .venv/bin/activate`
3. `pip install requests boto3 python-dotenv pydantic pytest`
4. `python src/coletar.py`

## Lacunas na série

## Lacunas na série

- 30/11/2026: sem coleta (motivo: ESCREVA AQUI O MOTIVO REAL).
- 07/12/2026: sem coleta (motivo: ESCREVA AQUI O MOTIVO REAL).
- Em 29/11 o servidor da turma ficou fora do ar por algumas horas; a coleta do dia foi gravada depois, no mesmo dia.
- Nenhum dia foi preenchido com dado inventado.

## Status

- Coleta bruta: concluída.
- Silver, gold, dashboard e carteira: ver `docs/rastreabilidade.md` (estado de cada requisito).