"""Allowlist de projetos Jira e espaços Confluence, imposta em código.

A lição da CVE-2026-152976: allowlist conferida DEPOIS de montar a
consulta (ou só documentada) não protege nada — a injeção muda a
consulta e a conferência lê a consulta já adulterada. Aqui a allowlist
é conferida sobre a INTENÇÃO estruturada, antes de qualquer montagem
ou chamada de API, e chave fora do formato fechado nem chega à lista.

Configuração só por ambiente (nunca versionada):
- ``JIRA_PROJETOS_PERMITIDOS=SUP,DEV,OPS``
- ``CONFLUENCE_ESPACOS_PERMITIDOS=DOCS,ENG``
Sem ambiente, vale o modo demo com projetos/espaços fictícios rotulados —
mas só sem credencial Atlassian real. Com base URL/token reais e sem
allowlist explícita, o servidor não sobe e as tools de busca recusam
(fail-closed, ESP-05 em 18/12/2026): a allowlist demo nunca vale sobre
projetos reais com os mesmos nomes.
"""

from __future__ import annotations

import os
import re

# Chave de projeto Jira: letra inicial, maiúsculas/dígitos/underscore.
_CHAVE_PROJETO_RE = re.compile(r"^[A-Z][A-Z0-9_]{1,19}$")
# Chave de espaço Confluence: mesmo formato fechado (sem til de espaço pessoal).
_CHAVE_ESPACO_RE = re.compile(r"^[A-Z][A-Z0-9_]{1,29}$")

PROJETOS_DEMO = ("SUP", "DEV", "OPS")
ESPACOS_DEMO = ("DOCS", "ENG")


class AllowlistError(ValueError):
    """Intenção fora da allowlist ou chave fora do formato fechado."""


# Presença de qualquer um destes indica intenção de API real (não demo):
# base/token configurados nunca combinam com allowlist fictícia.
_ENV_CREDENCIAL_REAL = ("JIRA_BASE_URL", "CONFLUENCE_BASE_URL", "JIRA_API_TOKEN")


def credencial_real_configurada() -> bool:
    return any(os.environ.get(nome, "").strip() for nome in _ENV_CREDENCIAL_REAL)


def _ler_env(nome: str, padrao: tuple[str, ...]) -> tuple[str, ...]:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        if credencial_real_configurada():
            raise AllowlistError(
                f"credencial Atlassian real configurada sem {nome} explícita: "
                "a allowlist demo não vale com credencial real (fail-closed); "
                f"defina {nome} com os projetos/espaços permitidos"
            )
        return padrao
    chaves = tuple(parte.strip().upper() for parte in bruto.split(",") if parte.strip())
    if not chaves:
        raise AllowlistError(f"{nome} definida mas vazia: allowlist explícita não pode ser vazia")
    return chaves


def projetos_permitidos() -> tuple[str, ...]:
    return _ler_env("JIRA_PROJETOS_PERMITIDOS", PROJETOS_DEMO)


def espacos_permitidos() -> tuple[str, ...]:
    return _ler_env("CONFLUENCE_ESPACOS_PERMITIDOS", ESPACOS_DEMO)


def modo_demo() -> bool:
    """Demo só sem credencial real e sem allowlist configurada."""
    return (
        not credencial_real_configurada()
        and not os.environ.get("JIRA_PROJETOS_PERMITIDOS")
        and not os.environ.get("CONFLUENCE_ESPACOS_PERMITIDOS")
    )


def validar_configuracao() -> None:
    """Trava de subida: credencial real exige as duas allowlists explícitas.

    Levanta ``AllowlistError`` antes de servir qualquer transporte; as
    tools também recusam pela mesma regra (defesa em profundidade).
    """
    if credencial_real_configurada():
        projetos_permitidos()
        espacos_permitidos()


def normalizar_chave(chave: object, tipo: str) -> str:
    """Normaliza e valida o formato fechado da chave (anti-disfarce).

    Rejeita unicode homóglifo (ex.: ``ЅUP`` com cirílico), espaço,
    aspa, comentário, operador e qualquer caractere fora de A–Z0–9_:
    chave disfarçada não é normalizada para dentro da allowlist, é
    rejeitada com erro claro.
    """
    padrao = _CHAVE_PROJETO_RE if tipo == "projeto" else _CHAVE_ESPACO_RE
    if not isinstance(chave, str):
        raise AllowlistError(f"chave de {tipo} deve ser texto")
    if not chave.isascii():
        raise AllowlistError(f"chave de {tipo} com caractere não-ASCII rejeitada: disfarce unicode não entra")
    normalizada = chave.strip().upper()
    if not padrao.match(normalizada):
        raise AllowlistError(f"chave de {tipo} fora do formato fechado (letra inicial, A–Z, 0–9, _): {chave!r:.40}")
    return normalizada


def conferir_projetos(projetos: list[str]) -> list[str]:
    """Valida formato + allowlist; devolve as chaves normalizadas."""
    permitidos = set(projetos_permitidos())
    normalizadas = [normalizar_chave(p, "projeto") for p in projetos]
    fora = [p for p in normalizadas if p not in permitidos]
    if fora:
        raise AllowlistError(
            f"projeto fora da allowlist: {', '.join(fora)}. Permitidos: {', '.join(sorted(permitidos))}"
        )
    return normalizadas


def conferir_espacos(espacos: list[str]) -> list[str]:
    """Valida formato + allowlist; devolve as chaves normalizadas."""
    permitidos = set(espacos_permitidos())
    normalizadas = [normalizar_chave(e, "espaço") for e in espacos]
    fora = [e for e in normalizadas if e not in permitidos]
    if fora:
        raise AllowlistError(
            f"espaço fora da allowlist: {', '.join(fora)}. Permitidos: {', '.join(sorted(permitidos))}"
        )
    return normalizadas
