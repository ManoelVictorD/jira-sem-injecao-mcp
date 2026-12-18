"""Construtor de JQL/CQL a partir da intenção — segura por construção.

Ordem inviolável: (1) allowlist conferida sobre a intenção, (2) só
então a consulta é montada, com enum fechado interpolado de tabela
interna e texto livre sempre citado/escapado. Não existe caminho em
que texto do agente vire operador, campo ou cláusula.
"""

from __future__ import annotations

from .allowlist import conferir_espacos, conferir_projetos
from .escape import citar_cql, citar_jql
from .validation import IntencaoCql, IntencaoJql

_ORDEM_JQL = {
    "atualizado_desc": "updated DESC",
    "atualizado_asc": "updated ASC",
    "criado_desc": "created DESC",
    "criado_asc": "created ASC",
    "prioridade_desc": "priority DESC",
}
_ORDEM_CQL = {
    "modificado_desc": "lastmodified desc",
    "modificado_asc": "lastmodified asc",
    "titulo_asc": "title asc",
}


def _lista_citada(valores: list[str], citar) -> str:
    return "(" + ", ".join(citar(v) for v in valores) + ")"


def montar_jql(intencao: IntencaoJql) -> str:
    """Monta a JQL. Levanta AllowlistError/TextoInseguroError sem montar."""
    projetos = conferir_projetos(intencao.projetos)
    clausulas = [f"project IN {_lista_citada(projetos, citar_jql)}"]
    if intencao.status:
        clausulas.append(f"status IN {_lista_citada(intencao.status, citar_jql)}")
    if intencao.tipos:
        clausulas.append(f"issuetype IN {_lista_citada(intencao.tipos, citar_jql)}")
    if intencao.prioridades:
        clausulas.append(f"priority IN {_lista_citada(intencao.prioridades, citar_jql)}")
    if intencao.texto:
        clausulas.append(f"text ~ {citar_jql(intencao.texto)}")
    return " AND ".join(clausulas) + f" ORDER BY {_ORDEM_JQL[intencao.ordenacao]}"


def montar_cql(intencao: IntencaoCql) -> str:
    """Monta a CQL. Levanta AllowlistError/TextoInseguroError sem montar."""
    espacos = conferir_espacos(intencao.espacos)
    clausulas = [f"space IN {_lista_citada(espacos, citar_cql)}"]
    clausulas.append(f"type IN {_lista_citada(intencao.tipos, citar_cql)}")
    if intencao.rotulo:
        clausulas.append(f"label = {citar_cql(intencao.rotulo, 'rotulo')}")
    if intencao.texto:
        clausulas.append(f"text ~ {citar_cql(intencao.texto)}")
    return " AND ".join(clausulas) + f" ORDER BY {_ORDEM_CQL[intencao.ordenacao]}"
