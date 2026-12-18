"""Cliente Atlassian (Jira/Confluence) + mock rotulado para demo/teste.

Credenciais só por ambiente, nunca versionadas nem registradas:
``JIRA_BASE_URL`` (https, sem userinfo), ``JIRA_EMAIL``,
``JIRA_API_TOKEN`` e, para o Confluence, ``CONFLUENCE_BASE_URL``
(padrão: a mesma base). Sem credencial, o servidor roda em modo demo
com dados fictícios rotulados — nenhuma chamada de rede acontece.

A consulta que chega aqui já foi montada pelo construtor a partir da
intenção conferida; o cliente nunca recebe JQL/CQL do agente.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request

_TIMEOUT_SEGUNDOS = 15
_RESPOSTA_MAX_BYTES = 1_000_000

# Dados fictícios do modo demo — rotulados como demo em toda resposta.
_TICKETS_DEMO = [
    {
        "chave": "SUP-101",
        "projeto": "SUP",
        "status": "Em andamento",
        "tipo": "Bug",
        "resumo": "Fila de atendimento lenta no pico da manhã",
    },
    {
        "chave": "SUP-102",
        "projeto": "SUP",
        "status": "A fazer",
        "tipo": "Tarefa",
        "resumo": "Revisar macro de primeira resposta",
    },
    {
        "chave": "DEV-201",
        "projeto": "DEV",
        "status": "Em revisão",
        "tipo": "História",
        "resumo": "Login com passkey para o painel do cliente",
    },
    {
        "chave": "OPS-301",
        "projeto": "OPS",
        "status": "Bloqueado",
        "tipo": "Tarefa",
        "resumo": "Janela de manutenção do banco de relatórios",
    },
]
_PAGINAS_DEMO = [
    {"id": "1001", "espaco": "DOCS", "tipo": "page", "titulo": "Guia de atendimento ao cliente"},
    {"id": "1002", "espaco": "ENG", "tipo": "page", "titulo": "Runbook de incidentes e escalonamento"},
    {"id": "1003", "espaco": "DOCS", "tipo": "blogpost", "titulo": "Novidades do trimestre"},
]


class ClienteError(RuntimeError):
    """Falha de configuração ou de chamada à API (sem segredo na mensagem)."""


def _base_url(nome: str) -> str:
    bruto = os.environ.get(nome, "").strip().rstrip("/")
    if not bruto:
        return ""
    partes = urllib.parse.urlsplit(bruto)
    if partes.scheme != "https" or not partes.hostname:
        raise ClienteError(f"{nome} deve ser uma URL https válida")
    if partes.username or partes.password:
        raise ClienteError(f"{nome} não pode conter credencial na URL; use JIRA_EMAIL/JIRA_API_TOKEN")
    return bruto


def configurado() -> bool:
    return bool(os.environ.get("JIRA_BASE_URL") and os.environ.get("JIRA_EMAIL") and os.environ.get("JIRA_API_TOKEN"))


def _chamar(url: str, corpo: dict | None) -> dict:
    email = os.environ.get("JIRA_EMAIL", "")
    token = os.environ.get("JIRA_API_TOKEN", "")
    credencial = base64.b64encode(f"{email}:{token}".encode()).decode()
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    requisicao = urllib.request.Request(  # noqa: S310 — URL https validada em _base_url
        url,
        data=dados,
        headers={
            "Authorization": f"Basic {credencial}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST" if corpo is not None else "GET",
    )
    try:
        with urllib.request.urlopen(requisicao, timeout=_TIMEOUT_SEGUNDOS) as resposta:  # noqa: S310  # nosec B310 — URL https validada em _base_url, sem userinfo
            bruto = resposta.read(_RESPOSTA_MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        raise ClienteError(f"API respondeu HTTP {e.code}") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ClienteError("falha de rede ao chamar a API (detalhe omitido por segurança)") from None
    if len(bruto) > _RESPOSTA_MAX_BYTES:
        raise ClienteError("resposta da API acima do teto de 1 MB")
    try:
        return json.loads(bruto.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ClienteError("resposta da API não é JSON válido") from None


def buscar_jira(jql: str, limite: int, projetos: list[str]) -> dict:
    """Executa a JQL já construída, ou filtra o mock no modo demo."""
    if not configurado():
        itens = [t for t in _TICKETS_DEMO if t["projeto"] in projetos][:limite]
        return {"modo": "demo", "total": len(itens), "itens": itens}
    base = _base_url("JIRA_BASE_URL")
    dados = _chamar(
        f"{base}/rest/api/3/search/jql",
        {"jql": jql, "maxResults": limite, "fields": ["summary", "status", "issuetype", "project"]},
    )
    itens = []
    for issue in dados.get("issues", [])[:limite]:
        campos = issue.get("fields", {}) if isinstance(issue, dict) else {}
        itens.append(
            {
                "chave": str(issue.get("key", ""))[:40],
                "projeto": str((campos.get("project") or {}).get("key", ""))[:40],
                "status": str((campos.get("status") or {}).get("name", ""))[:80],
                "tipo": str((campos.get("issuetype") or {}).get("name", ""))[:80],
                "resumo": str(campos.get("summary", ""))[:300],
            }
        )
    return {"modo": "api", "total": len(itens), "itens": itens}


def buscar_confluence(cql: str, limite: int, espacos: list[str]) -> dict:
    """Executa a CQL já construída, ou filtra o mock no modo demo."""
    if not configurado():
        itens = [p for p in _PAGINAS_DEMO if p["espaco"] in espacos][:limite]
        return {"modo": "demo", "total": len(itens), "itens": itens}
    base = _base_url("CONFLUENCE_BASE_URL") or _base_url("JIRA_BASE_URL")
    consulta = urllib.parse.urlencode({"cql": cql, "limit": limite})
    dados = _chamar(f"{base}/wiki/rest/api/content/search?{consulta}", None)
    itens = []
    for pagina in dados.get("results", [])[:limite]:
        if not isinstance(pagina, dict):
            continue
        itens.append(
            {
                "id": str(pagina.get("id", ""))[:40],
                "espaco": str((pagina.get("space") or {}).get("key", ""))[:40],
                "tipo": str(pagina.get("type", ""))[:40],
                "titulo": str(pagina.get("title", ""))[:300],
            }
        )
    return {"modo": "api", "total": len(itens), "itens": itens}
