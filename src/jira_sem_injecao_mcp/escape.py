"""Escape de texto livre por contexto (JQL e CQL) — o coração do produto.

A CVE-2026-152976 (mcp-atlassian 0.22.0–0.24.0, divulgada em 15/12/2026)
mostrou o agente montando JQL/CQL com texto do usuário interpolado: uma
aspa fecha a string, um ``OR`` abre outra cláusula e a allowlist de
projetos/espaços vira enfeite. Aqui o texto livre NUNCA vira sintaxe:
ele entra sempre entre aspas duplas, com barra invertida, aspas, curingas
e caracteres de controle escapados ou rejeitados, por contexto.

Regras (JQL e CQL compartilham a gramática de string entre aspas):
- ``\\`` vira ``\\\\`` (primeiro, sempre — senão o escape seguinte é anulado);
- ``"`` vira ``\\"`` (a string nunca fecha por dentro);
- quebra de linha/tabulação viram ``\\n``/``\\t`` literais escapados;
- demais caracteres de controle (C0/C1, incluindo NUL) são REJEITADOS;
- curingas de busca textual (``*`` e ``?`` no operador ``~``) viram
  ``\\*``/``\\?`` para o texto ser literal, não padrão;
- unicode é preservado como texto (acentos funcionam), mas caracteres
  de formatação invisíveis (zero-width, bidi override) são rejeitados:
  são o disfarce clássico de chave de projeto/espaço.
"""

from __future__ import annotations

import unicodedata

TEXTO_MAX = 500

# Formatação invisível: zero-width, marcas bidi, BOM, soft hyphen.
_INVISIBLE = {"\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad", "\u2060"}
_BIDI = {chr(c) for c in range(0x202A, 0x202F)} | {chr(c) for c in range(0x2066, 0x206A)}


class TextoInseguroError(ValueError):
    """Texto livre com caractere que não pode entrar numa consulta."""


def _validar_texto(texto: object, campo: str) -> str:
    if not isinstance(texto, str):
        raise TextoInseguroError(f"{campo} deve ser texto")
    if len(texto) > TEXTO_MAX:
        raise TextoInseguroError(f"{campo} acima do teto de {TEXTO_MAX} caracteres")
    for ch in texto:
        if ch in _INVISIBLE or ch in _BIDI:
            raise TextoInseguroError(f"{campo} contém caractere invisível de formatação (U+{ord(ch):04X})")
        if unicodedata.category(ch) == "Cc" and ch not in ("\n", "\t", "\r"):
            raise TextoInseguroError(f"{campo} contém caractere de controle (U+{ord(ch):04X})")
    return texto


def _escapar(texto: str, *, curingas: bool) -> str:
    saida = []
    for ch in texto:
        if ch == "\\":
            saida.append("\\\\")
        elif ch == '"':
            saida.append('\\"')
        elif ch == "\n" or ch == "\r":
            saida.append("\\n")
        elif ch == "\t":
            saida.append("\\t")
        elif curingas and ch in "*?":
            saida.append("\\" + ch)
        else:
            saida.append(ch)
    return "".join(saida)


def citar_jql(texto: str, campo: str = "texto") -> str:
    """Texto livre como string JQL entre aspas, escapado por contexto.

    Usado nos operadores ``~`` (busca textual, curingas escapados) e
    ``=``/``IN`` (valor literal). O retorno é sempre uma única string
    JQL: nenhuma aspa interna fecha o literal.
    """
    return '"' + _escapar(_validar_texto(texto, campo), curingas=True) + '"'


def citar_cql(texto: str, campo: str = "texto") -> str:
    """Texto livre como string CQL entre aspas, escapado por contexto.

    CQL usa a mesma gramática de aspas do JQL; curingas ``*``/``?`` do
    operador ``~`` também são escapados para busca literal.
    """
    return '"' + _escapar(_validar_texto(texto, campo), curingas=True) + '"'


def escapar_jql(texto: str) -> str:
    """Conteúdo escapado sem as aspas externas (para conferência/teste)."""
    return _escapar(_validar_texto(texto, "texto"), curingas=True)


def escapar_cql(texto: str) -> str:
    """Conteúdo escapado sem as aspas externas (para conferência/teste)."""
    return _escapar(_validar_texto(texto, "texto"), curingas=True)
