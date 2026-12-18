"""Esquema fechado da intenção estruturada (baseline M1).

O agente NUNCA entrega JQL/CQL pronta: entrega intenção (projeto,
status, texto, ordenação, limite) e o servidor monta a consulta.
Campo desconhecido é rejeitado (``extra="forbid"``), enum é fechado,
limite tem teto e texto livre tem tamanho máximo. Intenção fora do
esquema volta com erro claro, sem montar nada.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, field_validator

from .escape import TEXTO_MAX

STATUS_JIRA = ("A fazer", "Em andamento", "Em revisão", "Bloqueado", "Concluído")
TIPOS_JIRA = ("Bug", "Tarefa", "História", "Épico", "Subtarefa")
PRIORIDADES = ("Highest", "High", "Medium", "Low", "Lowest")
ORDENACOES_JQL = ("atualizado_desc", "atualizado_asc", "criado_desc", "criado_asc", "prioridade_desc")
TIPOS_CQL = ("page", "blogpost")
ORDENACOES_CQL = ("modificado_desc", "modificado_asc", "titulo_asc")
LIMITE_MAX = 100


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


def _lista_texto(v: object, campo: str, maximo: int) -> list[str]:
    if not isinstance(v, list) or not v:
        raise ValueError(f"{campo} deve ser lista não vazia")
    if len(v) > maximo:
        raise ValueError(f"{campo} acima do teto de {maximo} itens")
    for item in v:
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{campo} só aceita texto não vazio")
    return v


def _enum_lista(v: object, campo: str, permitidos: tuple[str, ...]) -> list[str]:
    itens = _lista_texto(v, campo, 10)
    for item in itens:
        if item not in permitidos:
            raise ValueError(f"{campo}: valor fora do enum fechado: {item!r:.40}. Permitidos: {', '.join(permitidos)}")
    return itens


def _texto_livre(v: object, campo: str) -> str:
    if v is None:
        return ""
    if not isinstance(v, str):
        raise ValueError(f"{campo} deve ser texto")
    if len(v) > TEXTO_MAX:
        raise ValueError(f"{campo} acima do teto de {TEXTO_MAX} caracteres")
    return v.strip()


def _limite(v: object) -> int:
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError("limite deve ser número inteiro")
    if not 1 <= v <= LIMITE_MAX:
        raise ValueError(f"limite deve ficar entre 1 e {LIMITE_MAX}")
    return v


def _ordenacao(v: object, permitidas: tuple[str, ...]) -> str:
    if not isinstance(v, str) or v not in permitidas:
        raise ValueError(f"ordenação fora do enum fechado. Permitidas: {', '.join(permitidas)}")
    return v


class IntencaoJql(_Base):
    """Intenção de busca no Jira — sem nenhum campo de JQL pronta."""

    projetos: list[str]
    status: list[str] = []
    tipos: list[str] = []
    prioridades: list[str] = []
    texto: str = ""
    ordenacao: str = "atualizado_desc"
    limite: int = 20

    @field_validator("projetos", mode="before")
    @classmethod
    def _projetos(cls, v: object) -> list[str]:
        return _lista_texto(v, "projetos", 10)

    @field_validator("status", mode="before")
    @classmethod
    def _status(cls, v: object) -> list[str]:
        return [] if v in (None, []) else _enum_lista(v, "status", STATUS_JIRA)

    @field_validator("tipos", mode="before")
    @classmethod
    def _tipos(cls, v: object) -> list[str]:
        return [] if v in (None, []) else _enum_lista(v, "tipos", TIPOS_JIRA)

    @field_validator("prioridades", mode="before")
    @classmethod
    def _prioridades(cls, v: object) -> list[str]:
        return [] if v in (None, []) else _enum_lista(v, "prioridades", PRIORIDADES)

    @field_validator("texto", mode="before")
    @classmethod
    def _texto(cls, v: object) -> str:
        return _texto_livre(v, "texto")

    @field_validator("ordenacao", mode="before")
    @classmethod
    def _ord(cls, v: object) -> str:
        return _ordenacao(v, ORDENACOES_JQL)

    @field_validator("limite", mode="before")
    @classmethod
    def _lim(cls, v: object) -> int:
        return _limite(v)


class IntencaoCql(_Base):
    """Intenção de busca no Confluence — sem nenhum campo de CQL pronta."""

    espacos: list[str]
    tipos: list[str] = ["page"]
    texto: str = ""
    rotulo: str = ""
    ordenacao: str = "modificado_desc"
    limite: int = 20

    @field_validator("espacos", mode="before")
    @classmethod
    def _espacos(cls, v: object) -> list[str]:
        return _lista_texto(v, "espacos", 10)

    @field_validator("tipos", mode="before")
    @classmethod
    def _tipos(cls, v: object) -> list[str]:
        return ["page"] if v in (None, []) else _enum_lista(v, "tipos", TIPOS_CQL)

    @field_validator("texto", mode="before")
    @classmethod
    def _texto(cls, v: object) -> str:
        return _texto_livre(v, "texto")

    @field_validator("rotulo", mode="before")
    @classmethod
    def _rotulo(cls, v: object) -> str:
        texto = _texto_livre(v, "rotulo")
        if len(texto) > 60:
            raise ValueError("rotulo acima do teto de 60 caracteres")
        return texto

    @field_validator("ordenacao", mode="before")
    @classmethod
    def _ord(cls, v: object) -> str:
        return _ordenacao(v, ORDENACOES_CQL)

    @field_validator("limite", mode="before")
    @classmethod
    def _lim(cls, v: object) -> int:
        return _limite(v)
