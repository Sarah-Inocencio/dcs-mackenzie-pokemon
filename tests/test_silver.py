import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from pydantic import ValidationError
from src.modelos import CdiDiario, CambioDiario


def test_cdi_invalido_e_recusado():
    with pytest.raises(ValidationError):
        CdiDiario(data="2026-12-10", taxa_dia="abc", chave_raw="x")


def test_cambio_invalido_e_recusado():
    with pytest.raises(ValidationError):
        CambioDiario(data="2026-12-10", cotacao_compra=None, cotacao_venda=5.7,
                     data_hora_cotacao="2026-12-10 13:00:00", boletim="Fechamento", chave_raw="x")