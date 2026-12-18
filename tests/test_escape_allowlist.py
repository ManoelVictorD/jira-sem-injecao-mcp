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
