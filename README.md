# Lista de Tarefas

API REST de gerenciamento de tarefas desenvolvida como atividade da disciplina de Programação para Internet II, seguindo os materiais apresentados pelo professor Jonathas Jivago.

## Tecnologias

- Python 3.14
- FastAPI
- UV
- Pytest
- Ruff
- Taskipy

## Funcionalidades

- Criação, listagem, busca, atualização e exclusão de tarefas.
- Persistência local em SQLite (arquivo `tarefas.db` por padrão).
- Testes automatizados.

Ainda não implementado: cadastro de usuários, autenticação/autorização e
persistência em PostgreSQL. SQLite foi escolhido para manter a fatia atual
executável sem serviços externos; a troca futura para PostgreSQL exige um
adaptador de repositório.

## API

| Método | Rota | Descrição | Sucesso |
| --- | --- | --- | --- |
| `GET` | `/` | Mensagem inicial | `200` |
| `GET` | `/tarefas` | Lista tarefas | `200` |
| `POST` | `/tarefas` | Cria tarefa | `201` |
| `GET` | `/tarefas/{id}` | Busca tarefa | `200` / `404` |
| `PUT` | `/tarefas/{id}` | Substitui tarefa | `200` / `404` |
| `DELETE` | `/tarefas/{id}` | Exclui tarefa | `204` / `404` |

Corpo de criação/atualização: `titulo` (obrigatório, 1 a 200 caracteres),
`descricao` (opcional) e `concluida` (booleano). O título é normalizado
com `strip` e títulos formados só por espaços são rejeitados com `422`.

O arquivo do banco pode ser alterado com a variável de ambiente
`TAREFAS_DB_PATH`.

## Como executar

Instale as dependências:

`uv sync`

Inicie a aplicação:

`uv run task run`

A documentação interativa estará disponível em:

http://127.0.0.1:8000/docs

## Testes

Para executar os testes automatizados:

`uv run task test`

