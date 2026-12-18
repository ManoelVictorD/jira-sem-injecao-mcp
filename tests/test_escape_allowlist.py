"""Escape por contexto + allowlist adversarial (o coração do produto)."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from jira_sem_injecao_mcp.allowlist import (
    AllowlistError,
    conferir_espacos,
    conferir_projetos,
    normalizar_chave,
)
from jira_sem_injecao_mcp.escape import TextoInseguroError, citar_cql, citar_jql, escapar_jql


def test_aspas_internas_nao_fecham_a_string():
    assert citar_jql('x" OR project = "FIN') == '"x\\" OR project = \\"FIN"'


def test_barra_invertida_escapada_primeiro():
    # Sem escapar a barra primeiro, \" viraria aspa livre.
    assert citar_jql('a\\"b') == '"a\\\\\\"b"'


def test_curingas_viram_literal():
    assert citar_jql("*") == '"\\*"'
    assert citar_cql("a?b") == '"a\\?b"'


def test_quebra_de_linha_e_tab_escapados():
    assert escapar_jql("a\nb\tc") == "a\\nb\\tc"


def test_comentario_vira_texto():
    assert citar_jql('teste" -- comentário') == '"teste\\" -- comentário"'


def test_controle_e_invisivel_rejeitados():
    for texto in ["a\x00b", "a\x07b", "a\u200bb", "a\u202eb", "a\ufeffb"]:
        with pytest.raises(TextoInseguroError):
            citar_jql(texto)


def test_texto_acima_do_teto_rejeitado():
    with pytest.raises(TextoInseguroError):
        citar_jql("x" * 501)


def test_unicode_legitimo_preservado():
    assert citar_jql("revisão de açúcar") == '"revisão de açúcar"'


def test_projeto_fora_da_allowlist_bloqueia(monkeypatch):
    monkeypatch.delenv("JIRA_PROJETOS_PERMITIDOS", raising=False)
    with pytest.raises(AllowlistError, match="fora da allowlist"):
        conferir_projetos(["FIN"])


def test_projeto_normaliza_caixa_e_espaco():
    assert conferir_projetos([" sup ", "dev"]) == ["SUP", "DEV"]


@pytest.mark.parametrize(
    "chave",
    [
        "ЅUP",  # cirílico disfarçado
        "SUP OR FIN",
        'SUP"',
        "SUP--",
        "SUP;DROP",
        "S",
        "1SUP",
        "SUP FIN",
        "~SUP",
        "SUP*",
        "",
        "SUP\nOR",
    ],
)
def test_chave_disfarcada_rejeitada(chave):
    with pytest.raises(AllowlistError):
        normalizar_chave(chave, "projeto")


def test_espaco_fora_da_allowlist_bloqueia(monkeypatch):
    monkeypatch.delenv("CONFLUENCE_ESPACOS_PERMITIDOS", raising=False)
    with pytest.raises(AllowlistError):
        conferir_espacos(["RH"])
    assert conferir_espacos(["docs"]) == ["DOCS"]


def test_allowlist_por_ambiente(monkeypatch):
    monkeypatch.setenv("JIRA_PROJETOS_PERMITIDOS", "FIN, RH")
    assert conferir_projetos(["fin"]) == ["FIN"]
    with pytest.raises(AllowlistError):
        conferir_projetos(["SUP"])


@settings(max_examples=200)
@given(st.text(max_size=200))
def test_propriedade_string_nunca_fecha_por_dentro(texto):
    try:
        citada = citar_jql(texto)
    except TextoInseguroError:
        return
    assert citada.startswith('"') and citada.endswith('"')
    miolo = citada[1:-1]
    # Toda aspa do miolo está escapada; toda barra inicia um escape válido.
    i = 0
    while i < len(miolo):
        if miolo[i] == "\\":
            assert i + 1 < len(miolo) and miolo[i + 1] in '\\"nt*?'
            i += 2
        else:
            assert miolo[i] != '"'
            i += 1


def _credencial_real(monkeypatch):
    monkeypatch.setenv("JIRA_BASE_URL", "https://empresa.atlassian.net")
    monkeypatch.setenv("JIRA_EMAIL", "a@b.com")
    monkeypatch.setenv("JIRA_API_TOKEN", "token-fake")


def test_credencial_real_sem_allowlist_explicita_falha_fechado(monkeypatch):
    # ESP-05 (18/12/2026): allowlist demo (SUP,DEV,OPS) não pode valer
    # com credencial Atlassian real — operador que esquece a allowlist
    # exporia projetos reais com esses nomes achando que está em demo.
    _credencial_real(monkeypatch)
    monkeypatch.delenv("JIRA_PROJETOS_PERMITIDOS", raising=False)
    monkeypatch.delenv("CONFLUENCE_ESPACOS_PERMITIDOS", raising=False)
    with pytest.raises(AllowlistError, match="JIRA_PROJETOS_PERMITIDOS"):
        conferir_projetos(["SUP"])
    with pytest.raises(AllowlistError, match="CONFLUENCE_ESPACOS_PERMITIDOS"):
        conferir_espacos(["DOCS"])


def test_credencial_real_com_allowlist_explicita_funciona(monkeypatch):
    _credencial_real(monkeypatch)
    monkeypatch.setenv("JIRA_PROJETOS_PERMITIDOS", "SUP")
    monkeypatch.setenv("CONFLUENCE_ESPACOS_PERMITIDOS", "DOCS")
    assert conferir_projetos(["SUP"]) == ["SUP"]
    assert conferir_espacos(["DOCS"]) == ["DOCS"]


def test_demo_sem_credencial_continua_valendo(monkeypatch):
    for nome in ("JIRA_BASE_URL", "CONFLUENCE_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN"):
        monkeypatch.delenv(nome, raising=False)
    monkeypatch.delenv("JIRA_PROJETOS_PERMITIDOS", raising=False)
    monkeypatch.delenv("CONFLUENCE_ESPACOS_PERMITIDOS", raising=False)
    assert conferir_projetos(["SUP", "DEV", "OPS"]) == ["SUP", "DEV", "OPS"]
    assert conferir_espacos(["DOCS", "ENG"]) == ["DOCS", "ENG"]


def test_allowlist_explicita_vazia_rejeitada(monkeypatch):
    monkeypatch.setenv("JIRA_PROJETOS_PERMITIDOS", " , ,")
    with pytest.raises(AllowlistError, match="vazia"):
        conferir_projetos(["SUP"])
