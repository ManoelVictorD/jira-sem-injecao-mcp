"""Servidor (tools diretas), __main__, cliente HTTP e caso inválido."""

from __future__ import annotations

import json

import pytest

from jira_sem_injecao_mcp import cliente, server, tools
from jira_sem_injecao_mcp.__main__ import main
from jira_sem_injecao_mcp.caso import validar_caso
from jira_sem_injecao_mcp.rate_limit import LIMITER
from jira_sem_injecao_mcp.validation import IntencaoCql, IntencaoJql


@pytest.fixture(autouse=True)
def _limpar(monkeypatch):
    for nome in (
        "JIRA_PROJETOS_PERMITIDOS",
        "CONFLUENCE_ESPACOS_PERMITIDOS",
        "JIRA_BASE_URL",
        "CONFLUENCE_BASE_URL",
        "JIRA_EMAIL",
        "JIRA_API_TOKEN",
    ):
        monkeypatch.delenv(nome, raising=False)
    LIMITER.reset()
    yield


def test_tools_do_servidor_diretas():
    assert "PERMITIDO" not in server.jira_montar_jql(["SUP"], texto="fila")  # JSON, não demo
    assert 'project IN (\\"SUP\\")' in server.jira_montar_jql(["SUP"])
    assert "demo" in server.jira_buscar(["SUP"])
    assert 'space IN (\\"DOCS\\")' in server.confluence_montar_cql(["DOCS"])
    assert "demo" in server.confluence_buscar(["DOCS"])
    assert "SUP" in server.consulta_allowlist()
    assert "CVE-2026-152976" in server.consulta_explicar_seguranca()
    assert "registros" in server.consulta_auditoria(5)
    assert "limite" in server.consulta_auditoria(0)
    assert "Argumentos inválidos" in server.jira_montar_jql(["SUP"], status=["Errado"])
    assert "Argumentos inválidos" in server.confluence_montar_cql(["DOCS"], tipos=["errado"])


def test_run_rejeita_host_externo():
    with pytest.raises(ValueError, match="localhost"):
        server.run(transport="streamable-http", host="0.0.0.0", port=8000)  # noqa: S104 — teste de rejeição


def test_main_versao_e_erros(capsys):
    assert main(["--version"]) == 0
    assert "jira-sem-injecao-mcp" in capsys.readouterr().out
    assert main(["--transport", "sse", "--host", "0.0.0.0"]) == 2  # noqa: S104 — teste de rejeição
    assert main(["--port", "0"]) == 2


def test_cliente_confluence_api(monkeypatch):
    monkeypatch.setenv("JIRA_BASE_URL", "https://empresa.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "a@b.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token-fake")
    monkeypatch.setattr(
        cliente,
        "_chamar",
        lambda url, corpo: {
            "results": [{"id": "1", "type": "page", "title": "Guia", "space": {"key": "DOCS"}}, "lixo"]
        },
    )
    resultado = cliente.buscar_confluence('space IN ("DOCS")', 5, ["DOCS"])
    assert resultado["modo"] == "api" and resultado["itens"][0]["titulo"] == "Guia"


def test_cliente_erros_sem_segredo(monkeypatch):
    monkeypatch.setenv("JIRA_BASE_URL", "http://empresa.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "a@b.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token-fake")
    with pytest.raises(cliente.ClienteError, match="https"):
        cliente.buscar_jira('project IN ("SUP")', 5, ["SUP"])


def test_tools_rate_limit_e_auditoria():
    for _ in range(120):
        tools.consulta_allowlist()
    dados = json.loads(tools.consulta_allowlist().split("\n", 1)[1])
    assert "Limite" in dados["erro"]
    LIMITER.reset()
    assert "registros" in tools.consulta_auditoria(3)


def test_caso_invalido_detectado():
    problemas = validar_caso({"cve": {"id": "CVE-0000", "versao_corrigida": "1.0"}, "fonte": {}})
    assert any("inventada" in p for p in problemas)
    assert any("obrigatório" in p for p in problemas)


def test_intencao_limites_extremos():
    assert IntencaoJql(projetos=["SUP"], limite=100).limite == 100
    assert IntencaoCql(espacos=["DOCS"]).tipos == ["page"]


def test_credencial_real_sem_allowlist_nao_sobe_nem_busca(monkeypatch, capsys):
    # Fail-closed na subida (main/run) e nas tools de busca (defesa em
    # profundidade), sem exceção crua para o cliente MCP.
    monkeypatch.setenv("JIRA_BASE_URL", "https://empresa.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "a@b.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token-fake")
    assert main([]) == 2
    assert "JIRA_PROJETOS_PERMITIDOS" in capsys.readouterr().err
    with pytest.raises(ValueError, match="JIRA_PROJETOS_PERMITIDOS"):
        server.run(transport="stdio")
    dados = json.loads(tools.jira_buscar(IntencaoJql(projetos=["SUP"])).split("\n", 1)[1])
    assert "JIRA_PROJETOS_PERMITIDOS" in dados["erro"]
    dados = json.loads(tools.consulta_allowlist().split("\n", 1)[1])
    assert "JIRA_PROJETOS_PERMITIDOS" in dados["erro"]


def test_transporte_http_declara_protecao_anti_rebinding():
    # ESP-05 (18/12/2026): Origin/Host permitidos declarados no código,
    # sem depender do padrão implícito do SDK (que desliga a proteção
    # quando transport_security não é passado).
    seguranca = server.SEGURANCA_TRANSPORTE_HTTP
    assert seguranca.enable_dns_rebinding_protection is True
    assert "127.0.0.1:*" in seguranca.allowed_hosts
    assert "localhost:*" in seguranca.allowed_hosts
    assert "http://127.0.0.1:*" in seguranca.allowed_origins
    assert "http://localhost:*" in seguranca.allowed_origins
    assert not any("*" == origem or origem.startswith("https://") for origem in seguranca.allowed_origins)


def test_explicacao_com_allowlist_real_sem_sup(monkeypatch):
    monkeypatch.setenv("JIRA_PROJETOS_PERMITIDOS", "FIN")
    dados = json.loads(tools.consulta_explicar_seguranca().split("\n", 1)[1])
    assert "não montado" in dados["exemplo_injecao_bloqueada"]["jql_gerada"]
