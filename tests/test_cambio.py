import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date
from src.gold import cambio_aplicavel

# PTAX de fechamento (so dias uteis). Valores ficticios de teste.
CAMBIOS = {
    date(2026, 10, 8): 5.00,    # quinta
    date(2026, 10, 9): 5.10,    # sexta
    date(2026, 10, 13): 5.30,   # terca (12/10 foi feriado)
}


def test_dia_util_usa_o_proprio_dia():
    assert cambio_aplicavel(date(2026, 10, 9), CAMBIOS) == (date(2026, 10, 9), 5.10)


def test_sabado_usa_sexta():
    assert cambio_aplicavel(date(2026, 10, 10), CAMBIOS) == (date(2026, 10, 9), 5.10)


def test_domingo_usa_sexta():
    assert cambio_aplicavel(date(2026, 10, 11), CAMBIOS) == (date(2026, 10, 9), 5.10)


def test_feriado_usa_ultimo_dia_util():
    assert cambio_aplicavel(date(2026, 10, 12), CAMBIOS) == (date(2026, 10, 9), 5.10)


def test_nunca_usa_cotacao_posterior():
    # 07/10 nao tem cotacao anterior. A de 08/10 e posterior e nao pode ser usada.
    assert cambio_aplicavel(date(2026, 10, 7), CAMBIOS) is None
    