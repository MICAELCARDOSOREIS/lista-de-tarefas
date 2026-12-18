import sqlite3
from datetime import datetime, timezone
from typing import Any

from app.schemas import TarefaCreate, TarefaUpdate


class TarefaRepository:
    def __init__(self, conexao: sqlite3.Connection) -> None:
        self._conexao = conexao

    def listar(self) -> list[dict[str, Any]]:
        linhas = self._conexao.execute(
            'SELECT id, titulo, descricao, concluida, criada_em '
            'FROM tarefas ORDER BY id'
        ).fetchall()
        return [self._para_dicionario(linha) for linha in linhas]

    def buscar(self, tarefa_id: int) -> dict[str, Any] | None:
        linha = self._conexao.execute(
            'SELECT id, titulo, descricao, concluida, criada_em '
            'FROM tarefas WHERE id = ?',
            (tarefa_id,),
        ).fetchone()
        return self._para_dicionario(linha) if linha else None

    def criar(self, dados: TarefaCreate) -> dict[str, Any]:
        cursor = self._conexao.execute(
            'INSERT INTO tarefas '
            '(titulo, descricao, concluida, criada_em) '
            'VALUES (?, ?, ?, ?)',
            (
                dados.titulo,
                dados.descricao,
                int(dados.concluida),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        self._conexao.commit()
        tarefa_id = cursor.lastrowid
        assert tarefa_id is not None
        return self.buscar(tarefa_id)

    def atualizar(
        self, tarefa_id: int, dados: TarefaUpdate
    ) -> dict[str, Any] | None:
        cursor = self._conexao.execute(
            'UPDATE tarefas '
            'SET titulo = ?, descricao = ?, concluida = ? '
            'WHERE id = ?',
            (
                dados.titulo,
                dados.descricao,
                int(dados.concluida),
                tarefa_id,
            ),
        )
        self._conexao.commit()
        if cursor.rowcount == 0:
            return None
        return self.buscar(tarefa_id)

    def excluir(self, tarefa_id: int) -> bool:
        cursor = self._conexao.execute(
            'DELETE FROM tarefas WHERE id = ?', (tarefa_id,)
        )
        self._conexao.commit()
        return cursor.rowcount > 0

    def fechar(self) -> None:
        self._conexao.close()

    @staticmethod
    def _para_dicionario(linha: sqlite3.Row) -> dict[str, Any]:
        return {
            'id': linha['id'],
            'titulo': linha['titulo'],
            'descricao': linha['descricao'],
            'concluida': bool(linha['concluida']),
            'criada_em': linha['criada_em'],
        }
