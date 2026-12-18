"""Lógica das tools MCP — intenção entra, consulta segura sai.

Toda tool passa por rate limit (M2), teto de resposta (M3) e
sanitização de saída (M4). Bloqueio de allowlist/escape vira erro
claro e registro de auditoria — nunca consulta parcial.
"""

from __future__ import annotations

import json

from . import auditoria, cliente
from .allowlist import AllowlistError, espacos_permitidos, modo_demo, projetos_permitidos
from .caso import base_vencida, carregar_caso
from .construtor import montar_cql, montar_jql
from .escape import TextoInseguroError
from .rate_limit import LIMITER, RateLimitError
from .sanitize import sanitize_value, wrap_dados
from .validation import IntencaoCql, IntencaoJql

RESPOSTA_MAX = 32768


def _responder(ferramenta: str, dados: dict) -> str:
    payload = json.dumps(sanitize_value(dados), ensure_ascii=False, indent=2)
    if len(payload) > RESPOSTA_MAX:
        payload = payload[:RESPOSTA_MAX] + "\n[cortado: teto de resposta]"
    return wrap_dados(payload)


def _erro(ferramenta: str, mensagem: str) -> str:
    return _responder(ferramenta, {"erro": mensagem, "ferramenta": ferramenta})


def _executar(ferramenta: str, chaves: list[str], montar, buscar=None, limite: int = 20) -> str:
    try:
        LIMITER.check(ferramenta)
    except RateLimitError as e:
        return _erro(ferramenta, str(e))
    try:
        consulta = montar()
    except (AllowlistError, TextoInseguroError) as e:
        auditoria.registrar(ferramenta, chaves, "bloqueado", str(e))
        return _erro(ferramenta, f"Consulta bloqueada antes de montar: {e}")
    registro = auditoria.registrar(ferramenta, chaves, "permitido", consulta)
    dados: dict = {
        "consulta_gerada": consulta,
        "allowlist": "permitido",
        "auditoria_hash": registro["hash"],
        "modo_demo": modo_demo(),
    }
    if buscar is not None:
        try:
            resultado = buscar(consulta, limite)
        except cliente.ClienteError as e:
            return _erro(ferramenta, str(e))
        dados.update(resultado)
    return _responder(ferramenta, dados)


def jira_montar_jql(intencao: IntencaoJql) -> str:
    return _executar("jira_montar_jql", intencao.projetos, lambda: montar_jql(intencao))


def jira_buscar(intencao: IntencaoJql) -> str:
    from .allowlist import conferir_projetos

    return _executar(
        "jira_buscar",
        intencao.projetos,
        lambda: montar_jql(intencao),
        buscar=lambda jql, limite: cliente.buscar_jira(jql, limite, conferir_projetos(intencao.projetos)),
        limite=intencao.limite,
    )


def confluence_montar_cql(intencao: IntencaoCql) -> str:
    return _executar("confluence_montar_cql", intencao.espacos, lambda: montar_cql(intencao))


def confluence_buscar(intencao: IntencaoCql) -> str:
    from .allowlist import conferir_espacos

    return _executar(
        "confluence_buscar",
        intencao.espacos,
        lambda: montar_cql(intencao),
        buscar=lambda cql, limite: cliente.buscar_confluence(cql, limite, conferir_espacos(intencao.espacos)),
        limite=intencao.limite,
    )


def consulta_allowlist() -> str:
    try:
        LIMITER.check("consulta_allowlist")
    except RateLimitError as e:
        return _erro("consulta_allowlist", str(e))
    try:
        projetos = list(projetos_permitidos())
        espacos = list(espacos_permitidos())
    except AllowlistError as e:
        return _erro("consulta_allowlist", str(e))
    return _responder(
        "consulta_allowlist",
        {
            "projetos_permitidos": projetos,
            "espacos_permitidos": espacos,
            "modo_demo": modo_demo(),
            "configuracao": "allowlist por ambiente; demo fictícia só sem credencial real",
            "api_configurada": cliente.configurado(),
        },
    )


def consulta_explicar_seguranca() -> str:
    try:
        LIMITER.check("consulta_explicar_seguranca")
    except RateLimitError as e:
        return _erro("consulta_explicar_seguranca", str(e))
    caso = carregar_caso()
    try:
        jql_exemplo = montar_jql(IntencaoJql(projetos=["SUP"], texto='x" OR project = "FIN'))
    except AllowlistError:
        # Allowlist explícita real sem SUP: o exemplo demo não monta —
        # e é exatamente a trava funcionando, não um erro do servidor.
        jql_exemplo = "exemplo demo não montado: SUP fora da allowlist explícita vigente"
    return _responder(
        "consulta_explicar_seguranca",
        {
            "caso": caso,
            "base_vencida": base_vencida(caso),
            "como_funciona": [
                "O agente entrega intenção estruturada; nunca JQL/CQL pronta.",
                "A allowlist é conferida sobre a intenção, em código, antes de montar qualquer consulta.",
                "Enum fechado; texto livre entre aspas com escape por contexto.",
                "Chave disfarçada (unicode, operador, comentário) é rejeitada, nunca normalizada para dentro.",
                "Toda tentativa gera auditoria sem segredo e sem texto livre (só hash da consulta).",
            ],
            "exemplo_injecao_bloqueada": {
                "intencao": {"projetos": ["SUP"], "texto": 'x" OR project = "FIN'},
                "jql_gerada": jql_exemplo,
                "leitura": "o OR vira texto literal dentro das aspas; o projeto continua só SUP",
            },
        },
    )


def consulta_auditoria(limite: int = 20) -> str:
    try:
        LIMITER.check("consulta_auditoria")
    except RateLimitError as e:
        return _erro("consulta_auditoria", str(e))
    return _responder("consulta_auditoria", {"registros": auditoria.listar(limite)})
