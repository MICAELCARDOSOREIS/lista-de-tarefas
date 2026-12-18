from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TarefaCreate(BaseModel):
    titulo: str = Field(min_length=1, max_length=200)
    descricao: str | None = Field(default=None, max_length=1000)
    concluida: bool = False

    @field_validator('titulo')
    @classmethod
    def titulo_nao_vazio(cls, valor: str) -> str:
        titulo = valor.strip()
        if not titulo:
            raise ValueError('o título não pode ficar vazio')
        return titulo


class TarefaUpdate(BaseModel):
    titulo: str = Field(min_length=1, max_length=200)
    descricao: str | None = Field(default=None, max_length=1000)
    concluida: bool

    @field_validator('titulo')
    @classmethod
    def titulo_nao_vazio(cls, valor: str) -> str:
        titulo = valor.strip()
        if not titulo:
            raise ValueError('o título não pode ficar vazio')
        return titulo


class Tarefa(BaseModel):
    id: int
    titulo: str
    descricao: str | None
    concluida: bool
    criada_em: datetime
