"""Piso de nascimento: identidade, UI, workflows, base do caso, frescor."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from jira_sem_injecao_mcp.caso import base_vencida, carregar_caso, validar_caso

RAIZ = Path(__file__).resolve().parent.parent


def test_sem_paleta_armadaine_nem_innerhtml():
    for caminho in [RAIZ / "docs" / "styles.css", RAIZ / "docs" / "index.html", RAIZ / "docs" / "app.js"]:
        texto = caminho.read_text(encoding="utf-8")
        for proibida in ("#0A1628", "#00D4B8", "#FFB020", "0a1628", "00d4b8", "ffb020"):
            assert proibida not in texto, caminho
    assert "innerHTML" not in (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")


def test_ui_abaixo_de_500_linhas():
    for nome in ("index.html", "styles.css", "app.js"):
        linhas = len((RAIZ / "docs" / nome).read_text(encoding="utf-8").splitlines())
        assert linhas <= 500, (nome, linhas)


def test_base_do_caso_valida_e_sincronizada():
    caso = carregar_caso()
    assert validar_caso(caso) == []
    origem = (RAIZ / "data" / "caso.json").read_bytes()
    assert origem == (RAIZ / "docs" / "data" / "caso.json").read_bytes()
    assert origem == (RAIZ / "src" / "jira_sem_injecao_mcp" / "data" / "caso.json").read_bytes()
    meta = json.loads((RAIZ / "data" / "caso.meta.json").read_text(encoding="utf-8"))
    assert meta["versao"] == caso["versao"]


def test_frescor_vencido_detectado():
    caso = carregar_caso()
    assert base_vencida(caso, hoje=date(2026, 12, 18)) is False
    assert base_vencida(caso, hoje=date(2027, 2, 1)) is True


def test_workflows_com_timeout_e_permissoes():
    workflows = list((RAIZ / ".github" / "workflows").glob("*.yml"))
    assert len(workflows) >= 10
    for caminho in workflows:
        texto = caminho.read_text(encoding="utf-8")
        assert "timeout-minutes" in texto, caminho.name
        assert "permissions:" in texto, caminho.name
        assert "\n  pull_request_target:" not in texto, caminho.name


def test_baselines_visuais_existem():
    for nome in ("desktop.png", "tablet.png", "mobile.png"):
        assert (RAIZ / "tests" / "visual-baselines" / nome).exists(), nome


def test_sem_residuo_do_modelo():
    proibidos = ["mcp-versao-segura", "mcp_versao_segura", "versao_segura", "snapshot.json"]
    for caminho in RAIZ.rglob("*"):
        if caminho.is_file() and caminho.suffix in (".py", ".md", ".yml", ".toml", ".js", ".html", ".css", ".json"):
            if (
                "visual-baselines" in str(caminho)
                or "node_modules" in str(caminho)
                or caminho.name == "test_elevacao.py"
            ):
                continue
            texto = caminho.read_text(encoding="utf-8", errors="ignore")
            for termo in proibidos:
                assert termo not in texto, (caminho, termo)


def _luminancia(hexa: str) -> float:
    canais = [int(hexa[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    lineares = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canais]
    return 0.2126 * lineares[0] + 0.7152 * lineares[1] + 0.0722 * lineares[2]


def _contraste(a: str, b: str) -> float:
    maior, menor = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (maior + 0.05) / (menor + 0.05)


def test_contraste_ciano_aa_sobre_fundo_e_superficie():
    """Regressão 18/12 (AUD-04 cético): axe em navegador real reprovou o
    .kicker (#0e7c96 sobre --fundo = 4,36:1, serious); o axe em jsdom não
    mede contraste. Token de rótulo precisa de AA nos dois fundos reais."""
    import re

    css = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")
    tokens = dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})", css))
    for fundo in ("--fundo", "--superficie"):
        razao = _contraste(tokens["--ciano-500"], tokens[fundo])
        assert razao >= 4.5, (fundo, razao)
