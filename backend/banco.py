"""
Persistencia em SQLite. Cada calculo feito no sistema vira uma linha
na tabela 'calculos', assim o historico pode ser recuperado depois.
"""

import json
import os
import sqlite3
from datetime import datetime

PASTA = os.path.dirname(os.path.abspath(__file__))
CAMINHO_BANCO = os.path.join(PASTA, "..", "dados", "banco.db")


def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row  # permite acessar coluna pelo nome
    return conexao


def criar_tabela():
    conexao = conectar()
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS calculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT NOT NULL,
            cliente TEXT,
            demanda REAL NOT NULL,
            custo_pedido REAL NOT NULL,
            custo_estoque REAL NOT NULL,
            preco REAL NOT NULL,
            capacidade REAL,
            lote_atual REAL,
            q_otimo REAL NOT NULL,
            custo_total REAL NOT NULL,
            na_fronteira INTEGER NOT NULL,
            resultado_json TEXT NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()


def salvar_calculo(cliente, resultado):
    entrada = resultado["entrada"]
    conexao = conectar()
    cursor = conexao.execute(
        """INSERT INTO calculos (data_hora, cliente, demanda, custo_pedido, custo_estoque,
               preco, capacidade, lote_atual, q_otimo, custo_total, na_fronteira, resultado_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            cliente,
            entrada["demanda"],
            entrada["custo_pedido"],
            entrada["custo_estoque"],
            entrada["preco"],
            entrada["capacidade"],
            entrada["lote_atual"],
            resultado["q_otimo"],
            resultado["custo_total_otimo"],
            1 if resultado["na_fronteira"] else 0,
            json.dumps(resultado),
        ),
    )
    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()
    return novo_id


def listar_calculos():
    conexao = conectar()
    linhas = conexao.execute(
        "SELECT id, data_hora, cliente, demanda, custo_pedido, custo_estoque, preco, "
        "capacidade, lote_atual, q_otimo, custo_total, na_fronteira FROM calculos ORDER BY id DESC"
    ).fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]


def buscar_calculo(id_calculo):
    conexao = conectar()
    linha = conexao.execute("SELECT * FROM calculos WHERE id = ?", (id_calculo,)).fetchone()
    conexao.close()
    if linha is None:
        return None
    dados = dict(linha)
    dados["resultado"] = json.loads(dados.pop("resultado_json"))
    return dados


def apagar_calculo(id_calculo):
    conexao = conectar()
    cursor = conexao.execute("DELETE FROM calculos WHERE id = ?", (id_calculo,))
    conexao.commit()
    apagou = cursor.rowcount > 0
    conexao.close()
    return apagou
