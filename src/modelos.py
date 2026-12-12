from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class Colecao(BaseModel):
    group_id: int
    nome: str
    sigla: str
    data_lancamento: date
    responsavel: str


class Produto(BaseModel):
    product_id: int
    group_id: int
    nome: str
    tipo_produto: str            # "carta" ou "selado"
    raridade: Optional[str] = None
    numero: Optional[str] = None
    image_url: Optional[str] = None
    url: Optional[str] = None


class PrecoDiario(BaseModel):
    data: date
    product_id: int
    group_id: int
    acabamento: str
    market_price: Optional[float] = None   # nulo nao e zero
    low_price: Optional[float] = None
    mid_price: Optional[float] = None
    high_price: Optional[float] = None
    moeda: str = "USD"
    fonte: str = "tcgcsv"
    chave_raw: str


class CambioDiario(BaseModel):
    data: date
    cotacao_compra: float
    cotacao_venda: float
    data_hora_cotacao: datetime
    boletim: str
    chave_raw: str


class CdiDiario(BaseModel):
    data: date
    taxa_dia: float              # em % ao dia, como publicada
    chave_raw: str


def tipo_do_produto(raridade: Optional[str]) -> str:
    """Tem Rarity -> carta. Nao tem -> selado."""
    return "carta" if raridade else "selado"