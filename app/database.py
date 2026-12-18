import sqlite3
from pathlib import Path


def conectar(caminho: Path) -> sqlite3.Connection:
    conexao = sqlite3.connect(caminho, check_same_thread=False)
    conexao.row_factory = sqlite3.Row
    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            concluida INTEGER NOT NULL DEFAULT 0,
            criada_em TEXT NOT NULL
        )
        """
    )
    conexao.commit()
    return conexao
