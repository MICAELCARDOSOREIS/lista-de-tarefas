from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from app.database import conectar
from app.main import app
from app.repository import TarefaRepository


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('TAREFAS_DB_PATH', str(tmp_path / 'tarefas.db'))
    with TestClient(app) as cliente:
        yield cliente


def test_read_root(client):
    response = client.get('/')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Olá, mundo!'}


def test_listar_tarefas_vazio(client):
    response = client.get('/tarefas')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


def test_criar_e_buscar_tarefa(client):
    criacao = client.post(
        '/tarefas',
        json={
            'titulo': '  Estudar FastAPI  ',
            'descricao': 'Ler a documentação',
            'concluida': False,
        },
    )

    assert criacao.status_code == HTTPStatus.CREATED
    tarefa = criacao.json()
    assert tarefa['id'] == 1
    assert tarefa['titulo'] == 'Estudar FastAPI'
    assert tarefa['descricao'] == 'Ler a documentação'
    assert tarefa['concluida'] is False

    busca = client.get(f'/tarefas/{tarefa["id"]}')

    assert busca.status_code == HTTPStatus.OK
    assert busca.json() == tarefa


def test_criar_tarefa_com_titulo_vazio(client):
    response = client.post('/tarefas', json={'titulo': '   '})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_listar_tarefas(client):
    client.post('/tarefas', json={'titulo': 'Primeira'})
    client.post('/tarefas', json={'titulo': 'Segunda'})

    response = client.get('/tarefas')

    assert [tarefa['titulo'] for tarefa in response.json()] == [
        'Primeira',
        'Segunda',
    ]


def test_atualizar_tarefa(client):
    criacao = client.post('/tarefas', json={'titulo': 'Original'})
    tarefa_id = criacao.json()['id']

    response = client.put(
        f'/tarefas/{tarefa_id}',
        json={'titulo': 'Atualizada', 'descricao': None, 'concluida': True},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['titulo'] == 'Atualizada'
    assert response.json()['concluida'] is True


def test_atualizar_tarefa_inexistente(client):
    response = client.put(
        '/tarefas/999',
        json={'titulo': 'Atualizada', 'concluida': False},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_buscar_tarefa_inexistente(client):
    response = client.get('/tarefas/999')

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_excluir_tarefa(client):
    criacao = client.post('/tarefas', json={'titulo': 'Descartável'})
    tarefa_id = criacao.json()['id']

    exclusao = client.delete(f'/tarefas/{tarefa_id}')

    assert exclusao.status_code == HTTPStatus.NO_CONTENT
    assert client.get(f'/tarefas/{tarefa_id}').status_code == (
        HTTPStatus.NOT_FOUND
    )


def test_excluir_tarefa_inexistente(client):
    response = client.delete('/tarefas/999')

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_tarefas_persistem_entre_conexoes(client, tmp_path):
    client.post('/tarefas', json={'titulo': 'Persistida'})

    repositorio = TarefaRepository(conectar(tmp_path / 'tarefas.db'))
    try:
        tarefas = repositorio.listar()
    finally:
        repositorio.fechar()

    assert [tarefa['titulo'] for tarefa in tarefas] == ['Persistida']
