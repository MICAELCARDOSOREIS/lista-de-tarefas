import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import Depends, FastAPI, HTTPException, Request, status

from app.database import conectar
from app.repository import TarefaRepository
from app.schemas import Tarefa, TarefaCreate, TarefaUpdate


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    caminho = Path(os.environ.get('TAREFAS_DB_PATH', 'tarefas.db'))
    app.state.repositorio = TarefaRepository(conectar(caminho))
    try:
        yield
    finally:
        app.state.repositorio.fechar()


app = FastAPI(lifespan=lifespan)


def get_repositorio(request: Request) -> TarefaRepository:
    return request.app.state.repositorio


@app.get('/')
def read_root():
    return {'message': 'Olá, mundo!'}


@app.get('/tarefas', response_model=list[Tarefa])
def listar_tarefas(
    repositorio: TarefaRepository = Depends(get_repositorio),
):
    return repositorio.listar()


@app.post(
    '/tarefas', response_model=Tarefa, status_code=status.HTTP_201_CREATED
)
def criar_tarefa(
    dados: TarefaCreate,
    repositorio: TarefaRepository = Depends(get_repositorio),
):
    return repositorio.criar(dados)


@app.get('/tarefas/{tarefa_id}', response_model=Tarefa)
def buscar_tarefa(
    tarefa_id: int,
    repositorio: TarefaRepository = Depends(get_repositorio),
):
    tarefa = repositorio.buscar(tarefa_id)
    if tarefa is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Tarefa não encontrada',
        )
    return tarefa


@app.put('/tarefas/{tarefa_id}', response_model=Tarefa)
def atualizar_tarefa(
    tarefa_id: int,
    dados: TarefaUpdate,
    repositorio: TarefaRepository = Depends(get_repositorio),
):
    tarefa = repositorio.atualizar(tarefa_id, dados)
    if tarefa is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Tarefa não encontrada',
        )
    return tarefa


@app.delete('/tarefas/{tarefa_id}', status_code=status.HTTP_204_NO_CONTENT)
def excluir_tarefa(
    tarefa_id: int,
    repositorio: TarefaRepository = Depends(get_repositorio),
):
    if not repositorio.excluir(tarefa_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Tarefa não encontrada',
        )
