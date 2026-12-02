"""Criação e acesso ao banco SQLite compartilhado.

Centraliza o arquivo persistente, a criação das conexões e o commit/rollback automático.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path


def get_database_path(app=None):
    if app is not None:
        return app.config["DATABASE"]
    return str(Path(__file__).resolve().parent / "instance" / "database.db")


# Bloco: resolução do banco utilizado pela aplicação ou pelos testes.

# Context manager: centraliza criação da pasta, transação, commit/rollback e fechamento seguro.
@contextmanager
def database_connection(app=None, caminho=None):
    destino = Path(caminho or get_database_path(app))
    destino.parent.mkdir(parents=True, exist_ok=True)
    conexao = sqlite3.connect(destino, timeout=30)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    try:
        with conexao:
            yield conexao
    finally:
        conexao.close()
