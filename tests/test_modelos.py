import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from pydantic import ValidationError
from src.modelos import PrecoDiario, tipo_do_produto


def test_preco_ausente_fica_nulo():
    p = PrecoDiario(data="2026-12-12", product_id=1, group_id=24722,
                    acabamento="Normal", market_price=None, chave_raw="x")
    assert p.market_price is None      # nulo, e nao zero


def test_preco_valido():
    p = PrecoDiario(data="2026-12-12", product_id=1, group_id=24722,
                    acabamento="Holofoil", market_price=8.21, chave_raw="x")
    assert p.market_price == 8.21


def test_registro_invalido_levanta_erro():
    with pytest.raises(ValidationError):
        PrecoDiario(data="2026-12-12", product_id="abc", group_id=24722,
                    acabamento="Normal", chave_raw="x")


def test_carta_tem_raridade():
    assert tipo_do_produto("Double Rare") == "carta"


def test_selado_nao_tem_raridade():
    assert tipo_do_produto(None) == "selado"