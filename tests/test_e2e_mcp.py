"""E2E MCP real — handshake com cliente oficial do SDK, stdio + Streamable HTTP."""

from __future__ import annotations

import http.client
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

REPO = Path(__file__).resolve().parent.parent
ENV = {**os.environ, "PYTHONPATH": str(REPO / "src") + os.pathsep + os.environ.get("PYTHONPATH", "")}
FERRAMENTAS = {
    "jira_montar_jql",
    "jira_buscar",
    "confluence_montar_cql",
    "confluence_buscar",
    "consulta_allowlist",
    "consulta_explicar_seguranca",
    "consulta_auditoria",
}


def _texto(result) -> str:
    return "\n".join(b.text for b in result.content if b.type == "text")


def _json(result) -> dict:
    texto = _texto(result)
    assert texto.startswith("[DADOS DE CONSULTA JIRA/CONFLUENCE")
    return json.loads(texto.split("\n", 1)[1])


@pytest.mark.asyncio
async def test_e2e_stdio():
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "jira_sem_injecao_mcp", "--transport", "stdio"], env=ENV
    )
    async with stdio_client(params) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            lista = await sessao.list_tools()
            assert {t.name for t in lista.tools} == FERRAMENTAS
            for tool in lista.tools:
                props = set((tool.input_schema or {}).get("properties", {}))
                assert not props & {"jql", "cql", "senha", "comando", "url", "token"}
            dados = _json(
                await sessao.call_tool("jira_montar_jql", {"projetos": ["SUP"], "texto": 'x" OR project = "FIN'})
            )
            assert dados["allowlist"] == "permitido"
            assert '\\"' in dados["consulta_gerada"]
            dados = _json(await sessao.call_tool("jira_buscar", {"projetos": ["FIN"]}))
            assert "bloqueada" in dados["erro"]
            dados = _json(await sessao.call_tool("consulta_allowlist", {}))
            assert dados["projetos_permitidos"] == ["SUP", "DEV", "OPS"]


@pytest.mark.asyncio
async def test_e2e_streamable_http():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    proc = subprocess.Popen(  # noqa: S603 — comando fixo, sem entrada externa
        [sys.executable, "-m", "jira_sem_injecao_mcp", "--transport", "streamable-http", "--port", str(porta)],
        cwd=REPO,
        env=ENV,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(150):
            try:
                with socket.create_connection(("127.0.0.1", porta), timeout=1):
                    break
            except OSError:
                time.sleep(0.2)
        else:
            pytest.fail("servidor streamable-http não subiu")
        # Anti DNS-rebinding declarado (ESP-05): Origin estranha -> 403 e
        # Host estranho -> 421, antes de qualquer tool responder.
        corpo = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        for cabecalhos, esperado in (
            ({"Origin": "https://site-malicioso.example"}, 403),
            ({"Host": "site-malicioso.example"}, 421),
        ):
            conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
            conexao.request(
                "POST",
                "/mcp",
                body=corpo,
                headers={"Content-Type": "application/json", "Accept": "application/json", **cabecalhos},
            )
            resposta = conexao.getresponse()
            resposta.read()
            conexao.close()
            assert resposta.status == esperado, cabecalhos
        async with streamable_http_client(f"http://127.0.0.1:{porta}/mcp") as (leitura, escrita):
            async with ClientSession(leitura, escrita) as sessao:
                await sessao.initialize()
                assert {t.name for t in (await sessao.list_tools()).tools} == FERRAMENTAS
                dados = _json(await sessao.call_tool("confluence_montar_cql", {"espacos": ["DOCS"], "texto": "guia"}))
                assert dados["consulta_gerada"].startswith('space IN ("DOCS")')
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
