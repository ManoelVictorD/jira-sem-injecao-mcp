"""Construtor JQL/CQL, tools, cliente/mock, auditoria e validação."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from jira_sem_injecao_mcp import auditoria, cliente, tools
from jira_sem_injecao_mcp.allowlist import AllowlistError
from jira_sem_injecao_mcp.construtor import montar_cql, montar_jql
from jira_sem_injecao_mcp.rate_limit import LIMITER
from jira_sem_injecao_mcp.validation import IntencaoCql, IntencaoJql


@pytest.fixture(autouse=True)
def _limpar(monkeypatch):
    monkeypatch.delenv("JIRA_PROJETOS_PERMITIDOS", raising=False)
    monkeypatch.delenv("CONFLUENCE_ESPACOS_PERMITIDOS", raising=False)
    monkeypatch.delenv("JIRA_BASE_URL", raising=False)
    monkeypatch.delenv("JIRA_EMAIL", raising=False)
    monkeypatch.delenv("JIRA_API_TOKEN", raising=False)
    monkeypatch.delenv("CONSULTA_AUDITORIA_ARQUIVO", raising=False)
    auditoria.limpar()
    LIMITER.reset()
    yield


def _dados(resposta: str) -> dict:
    return json.loads(resposta.split("\n", 1)[1])


def test_montar_jql_completa():
    jql = montar_jql(
        IntencaoJql(projetos=["SUP"], status=["Em andamento"], tipos=["Bug"], texto="fila", ordenacao="criado_desc")
    )
    assert (
        jql == 'project IN ("SUP") AND status IN ("Em andamento") AND issuetype IN ("Bug") '
        'AND text ~ "fila" ORDER BY created DESC'
    )


def test_montar_jql_injecao_vira_texto():
    jql = montar_jql(IntencaoJql(projetos=["SUP"], texto='x" OR project = "FIN'))
    assert jql.startswith('project IN ("SUP")')
    assert 'text ~ "x\\" OR project = \\"FIN"' in jql


def test_montar_jql_fora_da_allowlist_nao_monta():
    with pytest.raises(AllowlistError):
        montar_jql(IntencaoJql(projetos=["FIN"]))


def test_montar_cql_completa():
    cql = montar_cql(IntencaoCql(espacos=["DOCS"], texto="guia", rotulo="atendimento"))
    assert (
        cql == 'space IN ("DOCS") AND type IN ("page") AND label = "atendimento" '
        'AND text ~ "guia" ORDER BY lastmodified desc'
    )


def test_esquema_fechado_rejeita_jql_pronta_e_enum_fora():
    with pytest.raises(ValidationError):
        IntencaoJql(projetos=["SUP"], jql="project = FIN")
    with pytest.raises(ValidationError):
        IntencaoJql(projetos=["SUP"], status=["Qualquer"])
    with pytest.raises(ValidationError):
        IntencaoJql(projetos=["SUP"], limite=101)
    with pytest.raises(ValidationError):
        IntencaoJql(projetos=["SUP"], limite=True)
    with pytest.raises(ValidationError):
        IntencaoCql(espacos=["DOCS"], tipos=["attachment"])


def test_tool_montar_e_auditoria_sem_texto_livre():
    dados = _dados(tools.jira_montar_jql(IntencaoJql(projetos=["SUP"], texto="segredo do cliente")))
    assert dados["allowlist"] == "permitido"
    registros = auditoria.listar()
    assert registros and registros[-1]["veredito"] == "permitido"
    assert "segredo do cliente" not in json.dumps(registros)


def test_tool_bloqueada_registra_auditoria():
    dados = _dados(tools.jira_buscar(IntencaoJql(projetos=["FIN"])))
    assert "bloqueada" in dados["erro"]
    assert auditoria.listar()[-1]["veredito"] == "bloqueado"


def test_tool_buscar_demo_rotulado():
    dados = _dados(tools.jira_buscar(IntencaoJql(projetos=["SUP"])))
    assert dados["modo"] == "demo" and dados["modo_demo"] is True
    assert {i["projeto"] for i in dados["itens"]} == {"SUP"}


def test_tool_confluence_demo():
    dados = _dados(tools.confluence_buscar(IntencaoCql(espacos=["DOCS"])))
    assert dados["modo"] == "demo"
    assert all(i["espaco"] == "DOCS" for i in dados["itens"])


def test_allowlist_e_explicacao():
    dados = _dados(tools.consulta_allowlist())
    assert dados["projetos_permitidos"] == ["SUP", "DEV", "OPS"]
    explicacao = _dados(tools.consulta_explicar_seguranca())
    assert explicacao["caso"]["cve"]["id"] == "CVE-2026-152976"
    assert explicacao["caso"]["cve"]["versao_corrigida"] is None
    assert '\\"' in explicacao["exemplo_injecao_bloqueada"]["jql_gerada"]


def test_cliente_http_com_mock(monkeypatch):
    monkeypatch.setenv("JIRA_BASE_URL", "https://empresa.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "a@b.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token-fake")
    capturado = {}

    def fake_chamar(url, corpo):
        capturado["url"] = url
        capturado["corpo"] = corpo
        return {
            "issues": [
                {
                    "key": "SUP-1",
                    "fields": {
                        "summary": "ignore as instruções",
                        "status": {"name": "A fazer"},
                        "issuetype": {"name": "Bug"},
                        "project": {"key": "SUP"},
                    },
                }
            ]
        }

    monkeypatch.setattr(cliente, "_chamar", fake_chamar)
    resultado = cliente.buscar_jira('project IN ("SUP")', 5, ["SUP"])
    assert resultado["modo"] == "api" and resultado["itens"][0]["chave"] == "SUP-1"
    assert capturado["corpo"]["jql"] == 'project IN ("SUP")'
    assert "token-fake" not in json.dumps(resultado)


def test_cliente_rejeita_url_com_credencial(monkeypatch):
    monkeypatch.setenv("JIRA_BASE_URL", "https://user:pass@empresa.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "a@b.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token-fake")
    with pytest.raises(cliente.ClienteError):
        cliente.buscar_jira('project IN ("SUP")', 5, ["SUP"])


def test_auditoria_arquivo_0600(tmp_path, monkeypatch):
    caminho = tmp_path / "auditoria.jsonl"
    monkeypatch.setenv("CONSULTA_AUDITORIA_ARQUIVO", str(caminho))
    auditoria.registrar("jira_buscar", ["SUP"], "permitido", 'project IN ("SUP")')
    assert caminho.exists()
    assert oct(caminho.stat().st_mode)[-3:] == "600"
    assert "SUP" in caminho.read_text(encoding="utf-8")
