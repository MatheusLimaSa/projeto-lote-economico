"""Testes do modelo matematico. Rodar com:  pytest -v  (na raiz do projeto)"""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import otimizacao  # noqa: E402


def test_formula_fechada_harris():
    # Q* = raiz(2DS/H)
    r = otimizacao.resolver(7800, 120, 6, 18)
    assert r["q_otimo"] == pytest.approx(math.sqrt(2 * 7800 * 120 / 6), abs=0.01)


def test_segunda_derivada_positiva_e_minimo():
    r = otimizacao.resolver(7800, 120, 6, 18)
    assert r["segunda_derivada_no_ponto"] > 0
    assert "minimo" in r["classificacao"]


def test_primeira_derivada_troca_de_sinal():
    r = otimizacao.resolver(2600, 60, 6.5, 19)
    t = r["teste_primeira_derivada"]
    assert t["derivada_antes"] < 0 < t["derivada_depois"]


def test_no_otimo_custo_pedido_igual_custo_estoque():
    # propriedade conhecida do EOQ: D*S/Q* = H*Q*/2
    D, S, H = 15600, 150, 7
    q = otimizacao.resolver(D, S, H, 17)["q_critico"]
    assert D * S / q == pytest.approx(H * q / 2, rel=1e-3)


def test_restricao_capacidade_leva_a_fronteira():
    r = otimizacao.resolver(7800, 120, 6, 18, capacidade=400)
    assert r["na_fronteira"] is True
    assert r["q_otimo"] == 400


def test_capacidade_folgada_nao_muda_resultado():
    r = otimizacao.resolver(7800, 120, 6, 18, capacidade=600)
    assert r["na_fronteira"] is False
    assert r["q_otimo"] == pytest.approx(558.57, abs=0.01)


@pytest.mark.parametrize("D,S,H,c,cap", [
    (7800, 120, 6, 18, 600),
    (7800, 120, 6, 18, 400),
    (2600, 60, 6.5, 19, 300),
    (1200, 80, 5, 22, 150),
    (15600, 150, 7, 17, 1000),
])
def test_compara_com_busca_exaustiva(D, S, H, c, cap):
    # solucao de referencia (forca bruta de 1 em 1 kg) tem que bater com o SymPy
    r = otimizacao.resolver(D, S, H, c, capacidade=cap)
    busca = r["verificacao_numerica"]
    assert abs(busca["q_busca"] - r["q_otimo"]) <= 1
    assert busca["custo_busca"] == pytest.approx(r["custo_total_otimo"], rel=1e-4)


def test_lote_otimo_nunca_e_pior_que_atual():
    r = otimizacao.resolver(7800, 120, 6, 18, capacidade=600, lote_atual=150)
    assert r["comparacao"]["economia_anual"] > 0


def test_validacao_rejeita_negativo():
    with pytest.raises(ValueError):
        otimizacao.validar_entrada({"demanda": -1, "custo_pedido": 1, "custo_estoque": 1, "preco": 1})


def test_validacao_rejeita_texto():
    with pytest.raises(ValueError):
        otimizacao.validar_entrada({"demanda": "abc", "custo_pedido": 1, "custo_estoque": 1, "preco": 1})


def test_validacao_campo_faltando():
    with pytest.raises(ValueError):
        otimizacao.validar_entrada({"demanda": 10})


def test_modelo_geral_simbolico():
    m = otimizacao.modelo_geral()
    assert "sqrt" in m["ponto_critico"]
