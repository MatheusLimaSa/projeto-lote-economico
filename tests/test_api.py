"""Testes das rotas da API (usa um banco temporario)."""
import io
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import banco  # noqa: E402


@pytest.fixture
def cliente(tmp_path):
    banco.CAMINHO_BANCO = str(tmp_path / "teste.db")
    import app as aplicacao
    banco.criar_tabela()
    aplicacao.app.config["TESTING"] = True
    return aplicacao.app.test_client()


def test_calcular_e_historico(cliente):
    resp = cliente.post("/api/calcular", json={
        "cliente": "Teste", "demanda": 7800, "custo_pedido": 120,
        "custo_estoque": 6, "preco": 18, "capacidade": 600, "lote_atual": 150,
    })
    assert resp.status_code == 201
    dados = resp.get_json()
    assert dados["q_otimo"] == pytest.approx(558.57, abs=0.01)

    lista = cliente.get("/api/historico").get_json()
    assert len(lista) == 1
    detalhe = cliente.get(f"/api/historico/{dados['id']}").get_json()
    assert detalhe["resultado"]["q_otimo"] == dados["q_otimo"]


def test_entrada_invalida_400(cliente):
    resp = cliente.post("/api/calcular", json={"demanda": -5, "custo_pedido": 1, "custo_estoque": 1, "preco": 1})
    assert resp.status_code == 400
    assert "erro" in resp.get_json()


def test_sem_json_400(cliente):
    resp = cliente.post("/api/calcular", data="nada")
    assert resp.status_code == 400


def test_apagar_inexistente_404(cliente):
    assert cliente.delete("/api/historico/999").status_code == 404


def test_importar_e_exportar(cliente):
    csv_texto = (
        "cliente,demanda,custo_pedido,custo_estoque,preco,capacidade,lote_atual\n"
        "A,5000,100,5,20,,\n"
        "B,-1,100,5,20,,\n"
    )
    resp = cliente.post("/api/importar", data={"arquivo": (io.BytesIO(csv_texto.encode()), "x.csv")},
                        content_type="multipart/form-data")
    dados = resp.get_json()
    assert len(dados["importados"]) == 1
    assert len(dados["erros"]) == 1

    exportado = cliente.get("/api/exportar")
    assert exportado.status_code == 200
    assert "q_otimo" in exportado.get_data(as_text=True)
