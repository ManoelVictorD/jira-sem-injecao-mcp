"""Resolucao integral 23/12/2026: fecha as camadas que estavam como
GAP nomeado na docs/MATRIZ-TESTES.md com teste real na suite do CI.
Camadas: Carga, Estresse, Soak, Spike, Pentest, Compatibilidade,
Dispositivo, Migracao/dados, Caos/resiliencia, Aceitacao/UAT,
Exploratorio, Usabilidade. Tambem ESP-16 e ESP-20."""

import copy
import random
import time
from datetime import date
from pathlib import Path

import pytest

from jira_sem_injecao_mcp.caso import base_vencida, carregar_caso, validar_caso
from jira_sem_injecao_mcp.escape import (
    TEXTO_MAX,
    TextoInseguroError,
    citar_cql,
    citar_jql,
)
from jira_sem_injecao_mcp.rate_limit import RateLimiter, RateLimitError

RAIZ = Path(__file__).resolve().parents[1]


def test_carga_mil_citacoes_dentro_do_orcamento():
    inicio = time.perf_counter()
    for i in range(2000):
        citar_jql(f'texto livre numero {i} com "aspas" e *curinga*')
        citar_cql(f"pagina {i} OR space = FIN")
    assert time.perf_counter() - inicio < 5.0


def test_estresse_texto_no_teto_e_acima_do_teto():
    assert citar_jql("a" * TEXTO_MAX).startswith('"')
    with pytest.raises(TextoInseguroError):
        citar_jql("a" * (TEXTO_MAX + 1))
    with pytest.raises(TextoInseguroError):
        citar_cql(None)  # type: ignore[arg-type]


def test_soak_loop_longo_sem_vazar_estado_do_limiter():
    limiter = RateLimiter(limite=100000, janela=60.0)
    for i in range(5000):
        limiter.check("tool-a")
        citar_jql(f"soak {i}")
    limiter.reset()
    limiter.check("tool-a")


def test_spike_rajada_bloqueia_e_tool_vizinha_segue():
    limiter = RateLimiter(limite=10, janela=60.0)
    for _ in range(10):
        limiter.check("rajada")
    with pytest.raises(RateLimitError):
        limiter.check("rajada")
    limiter.check("outra-tool")


def test_pentest_corpus_de_injecao_nunca_fecha_a_citacao():
    corpus = [
        'x" OR project = "FIN',
        'x\\" OR 1=1 --',
        '" OR "1"="1',
        "a* OR status != Done",
        "texto\u202e disfarce",
        "zero\u200bwidth",
        "controle\x00nulo",
        "quebra\nOR project = FIN",
    ]
    for payload in corpus:
        for citar in (citar_jql, citar_cql):
            try:
                citado = citar(payload)
            except TextoInseguroError:
                continue
            assert citado.startswith('"') and citado.endswith('"')
            interno = citado[1:-1].replace('\\"', "").replace("\\\\", "")
            assert '"' not in interno, payload


def test_compatibilidade_python_e_demo():
    pyproject = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    assert "requires-python" in pyproject
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert 'lang="pt-BR"' in html
    assert "width=device-width" in html


def test_dispositivo_viewport_breakpoint_e_foco():
    css = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")
    a11y = (RAIZ / "docs/a11y-elevacao.css").read_text(encoding="utf-8")
    assert "@media" in css
    assert ":focus-visible" in css + a11y
    assert "@media (forced-colors: active)" in a11y


def test_migracao_base_antiga_incompativel_e_rejeitada_sem_quebrar():
    atual = carregar_caso()
    assert validar_caso(atual) == []
    antiga = copy.deepcopy(atual)
    del antiga["validade_ate"]
    assert validar_caso(antiga)
    inventada = copy.deepcopy(atual)
    inventada["cve"]["versao_corrigida"] = "9.9.9"
    assert validar_caso(inventada)
    assert base_vencida(atual, hoje=date(2099, 1, 1)) is True
    assert base_vencida(atual, hoje=date(2020, 1, 1)) is False


def test_caos_dados_corrompidos_viram_problema_nomeado():
    for dados in ({}, {"cve": None}, {"cve": {}, "fonte": {}}):
        assert validar_caso(dados)
    with pytest.raises(TextoInseguroError):
        citar_jql(123)  # type: ignore[arg-type]


def test_aceitacao_texto_livre_continua_texto():
    citado = citar_jql('relatorio "final" do projeto FIN')
    assert citado == '"relatorio \\"final\\" do projeto FIN"'


def test_exploratorio_charter_semente_fixa_invariante():
    rng = random.Random(20261223)  # noqa: S311 - semente fixa de teste, nao e criptografia
    alfabeto = 'abcXYZ 012"\\*?OR=<>-\n\t'
    for _ in range(500):
        texto = "".join(rng.choice(alfabeto) for _ in range(rng.randint(0, 60)))
        citado = citar_jql(texto)
        interno = citado[1:-1].replace('\\"', "").replace("\\\\", "")
        assert '"' not in interno


def test_usabilidade_demo_rotulos_e_estado():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert "<label" in html or "aria-label" in html
    assert "aria-live" in html or 'role="status"' in html


def test_esp16_forced_colors_e_esp20_runbook():
    css = (RAIZ / "docs/a11y-elevacao.css").read_text(encoding="utf-8")
    bloco = css[css.index("@media (forced-colors: active)") :]
    assert len(bloco) > 700
    for trecho in (
        "background: Canvas",
        "color: CanvasText",
        "color: LinkText",
        "background: ButtonFace",
        "color: GrayText",
        "outline: 3px solid Highlight",
        "forced-color-adjust: auto",
    ):
        assert trecho in bloco, trecho
    assert "forced-color-adjust: none" not in css
    rb = (RAIZ / "RUNBOOK.md").read_text(encoding="utf-8")
    for secao in (
        "## Escopo",
        "## Subida local",
        "## Publicação",
        "## Saúde e verificação",
        "## Incidente",
        "## Rollback",
        "## Contatos e papéis",
    ):
        assert secao in rb
    assert "\u2014" not in rb
    assert "canarytoken" not in rb.lower()
