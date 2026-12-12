import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date
from src.carteira import (comprar, valor_liquidacao, rende_caixa, escolher_selado,
                          escolher_cesta, escolher_propria, perda_maxima, simular)


def test_comprar_unidades_inteiras():
    assert comprar(1000, 150, 5) == (1, 250)      # custo 750: 1 unidade, sobra 250


def test_comprar_sem_dinheiro_suficiente():
    assert comprar(1000, 300, 5) == (0, 1000)     # custo 1500: nao compra nada


def test_valor_de_liquidacao_com_taxa():
    # 2 * 100 * 0,85 * 5 + 10 de caixa = 860
    assert valor_liquidacao(2, 100, 0.15, 5, 10) == 860


def test_caixa_rende_cdi():
    assert rende_caixa(1000, 0.05) == 1000.5      # 0,05% ao dia


def test_selado_maior_que_cabe_no_orcamento():
    selados = [("a", 1500), ("b", 264), ("c", 117), ("d", 60)]
    assert escolher_selado(selados, 5.5, 1000) == "c"


def test_selado_nenhum_cabe():
    assert escolher_selado([("a", 1500)], 5.5, 1000) is None


def test_cesta_pega_as_mais_caras():
    cartas = [("a", 10), ("b", 30), ("c", 20), ("d", 5)]
    assert escolher_cesta(cartas, 2) == ["b", "c"]


def test_propria_pega_as_mais_baratas_acima_do_piso():
    cartas = [("a", 3), ("b", 6), ("c", 8), ("d", 5), ("e", 7), ("f", 20)]
    assert escolher_propria(cartas, n=3, piso=5) == ["b", "e", "c"]


def test_perda_maxima():
    assert perda_maxima([100, 120, 90, 110]) == 0.25


def test_preco_ausente_usa_ultimo_observado_e_marca_o_dia():
    dias = [date(2026, 12, 1), date(2026, 12, 2)]
    precos = {"x": {date(2026, 12, 1): 10.0}}            # sem preco em 02/12
    cambio = {d: (5.0, 5.0, 0.0) for d in dias}          # compra, venda, cdi
    res = simular([("x", 1)], 0.0, dias, precos, cambio, taxa=0.0)
    assert res[1] == (date(2026, 12, 2), 50.0, True)


def test_caixa_rende_so_depois_do_primeiro_dia():
    dias = [date(2026, 12, 1), date(2026, 12, 2)]
    cambio = {d: (5.0, 5.0, 1.0) for d in dias}          # cdi 1% ao dia
    res = simular([], 1000.0, dias, {}, cambio, taxa=0.0)
    assert res[0][1] == 1000.0
    assert round(res[1][1], 2) == 1010.0



def test_composicao_nao_depende_de_dias_futuros():
    dia1 = [("a", 6.0), ("b", 8.0), ("c", 7.0)]
    com_futuro = dia1 + [("d", 5.5)]   # carta "nova" so aparece depois
    # a escolha usa apenas os precos do primeiro dia recebido
    assert escolher_propria(dia1, n=2, piso=5) == ["a", "c"]
    assert escolher_propria(dia1, n=2, piso=5) == escolher_propria(list(dia1), n=2, piso=5)
    assert "d" not in escolher_propria(dia1, n=2, piso=5)
    assert "d" in escolher_propria(com_futuro, n=4, piso=5)