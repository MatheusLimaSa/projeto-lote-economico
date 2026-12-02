"""
API Flask do sistema "Lote Certo" - calcula o lote economico de compra.

Rotas:
    GET    /                     -> pagina do front end
    GET    /api/modelo           -> formulas gerais (simbolicas)
    POST   /api/calcular         -> calcula a solucao otima e salva no banco
    GET    /api/historico        -> lista calculos salvos
    GET    /api/historico/<id>   -> detalhes de um calculo
    DELETE /api/historico/<id>   -> apaga um calculo
    GET    /api/exportar         -> baixa o historico em CSV
    POST   /api/importar         -> envia um CSV com varios cenarios
"""

import csv
import io
import logging
import os

from flask import Flask, Response, jsonify, request, send_from_directory

import banco
import otimizacao

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_FRONT = os.path.join(PASTA, "..", "frontend")
PASTA_LOGS = os.path.join(PASTA, "..", "logs")
os.makedirs(PASTA_LOGS, exist_ok=True)

# ---------- logs ----------
logging.basicConfig(
    filename=os.path.join(PASTA_LOGS, "app.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("lote_certo")

app = Flask(__name__, static_folder=PASTA_FRONT, static_url_path="")
banco.criar_tabela()


def ler_numero(valor):
    """Converte para float, ou devolve None se vier vazio."""
    if valor is None or valor == "":
        return None
    return float(valor)


def calcular_e_salvar(dados):
    """Valida, calcula e salva. Usado pela rota /calcular e pela importacao."""
    otimizacao.validar_entrada(dados)
    resultado = otimizacao.resolver(
        demanda=float(dados["demanda"]),
        custo_pedido=float(dados["custo_pedido"]),
        custo_estoque=float(dados["custo_estoque"]),
        preco=float(dados["preco"]),
        capacidade=ler_numero(dados.get("capacidade")),
        lote_atual=ler_numero(dados.get("lote_atual")),
    )
    cliente = dados.get("cliente") or "Sem nome"
    resultado["id"] = banco.salvar_calculo(cliente, resultado)
    resultado["cliente"] = cliente
    log.info("Calculo %s salvo: cliente=%s Q*=%s", resultado["id"], cliente, resultado["q_otimo"])
    return resultado


# ---------- rotas ----------
@app.route("/")
def index():
    return send_from_directory(PASTA_FRONT, "index.html")


@app.route("/api/modelo", methods=["GET"])
def modelo():
    return jsonify(otimizacao.modelo_geral())


@app.route("/api/calcular", methods=["POST"])
def calcular():
    dados = request.get_json(silent=True)
    if dados is None:
        return jsonify({"erro": "Envie os dados em formato JSON"}), 400
    try:
        resultado = calcular_e_salvar(dados)
        return jsonify(resultado), 201
    except ValueError as e:
        log.warning("Entrada invalida: %s | dados=%s", e, dados)
        return jsonify({"erro": str(e)}), 400


@app.route("/api/historico", methods=["GET"])
def historico():
    return jsonify(banco.listar_calculos())


@app.route("/api/historico/<int:id_calculo>", methods=["GET"])
def detalhe(id_calculo):
    calculo = banco.buscar_calculo(id_calculo)
    if calculo is None:
        return jsonify({"erro": "Calculo nao encontrado"}), 404
    return jsonify(calculo)


@app.route("/api/historico/<int:id_calculo>", methods=["DELETE"])
def apagar(id_calculo):
    if banco.apagar_calculo(id_calculo):
        log.info("Calculo %s apagado", id_calculo)
        return jsonify({"mensagem": "Apagado"})
    return jsonify({"erro": "Calculo nao encontrado"}), 404


@app.route("/api/exportar", methods=["GET"])
def exportar():
    linhas = banco.listar_calculos()
    saida = io.StringIO()
    colunas = ["id", "data_hora", "cliente", "demanda", "custo_pedido", "custo_estoque",
               "preco", "capacidade", "lote_atual", "q_otimo", "custo_total", "na_fronteira"]
    escritor = csv.DictWriter(saida, fieldnames=colunas)
    escritor.writeheader()
    for linha in linhas:
        escritor.writerow(linha)
    log.info("Historico exportado (%d linhas)", len(linhas))
    return Response(
        saida.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=historico_lote_certo.csv"},
    )


@app.route("/api/importar", methods=["POST"])
def importar():
    """Recebe um CSV com colunas: cliente,demanda,custo_pedido,custo_estoque,preco,capacidade,lote_atual"""
    arquivo = request.files.get("arquivo")
    if arquivo is None:
        return jsonify({"erro": "Envie um arquivo no campo 'arquivo'"}), 400

    texto = arquivo.read().decode("utf-8-sig")
    leitor = csv.DictReader(io.StringIO(texto))
    importados, erros = [], []
    for numero, linha in enumerate(leitor, start=2):  # linha 1 e o cabecalho
        try:
            r = calcular_e_salvar(linha)
            importados.append({"id": r["id"], "cliente": r["cliente"], "q_otimo": r["q_otimo"]})
        except ValueError as e:
            erros.append({"linha": numero, "erro": str(e)})
    log.info("Importacao: %d ok, %d com erro", len(importados), len(erros))
    return jsonify({"importados": importados, "erros": erros})


@app.errorhandler(Exception)
def erro_geral(e):
    # erros HTTP normais (404 de rota, por exemplo) passam direto
    if hasattr(e, "code") and isinstance(e.code, int):
        return jsonify({"erro": str(e)}), e.code
    log.exception("Erro inesperado")
    return jsonify({"erro": "Erro interno no servidor"}), 500


if __name__ == "__main__":
    print("Servidor rodando em http://127.0.0.1:5000")
    app.run(debug=True)
