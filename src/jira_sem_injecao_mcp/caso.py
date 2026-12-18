"""Caso de referência versionado (CVE-2026-152976) com fonte e validade.

Só o que a análise de mercado de 16/12/2026 registra: mcp-atlassian
0.22.0–0.24.0, injeção JQL/CQL contornando allowlists de projetos e
espaços, divulgada em 15/12/2026. Nada além disso é afirmado — sem
versão corrigida inventada, sem severidade inventada. A base tem
validade: vencida, as respostas declaram ``base_vencida`` e o
workflow de frescor reprova até a re-cura na fonte.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

_DIRETORIO = Path(__file__).resolve().parent


def carregar_caso() -> dict:
    caminho = _DIRETORIO / "data" / "caso.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


def validar_caso(dados: dict) -> list[str]:
    problemas = []
    for campo in ("versao", "gerado_em", "validade_ate", "cve", "fonte", "invariante"):
        if not dados.get(campo):
            problemas.append(f"campo obrigatório ausente: {campo}")
    cve = dados.get("cve") or {}
    if cve.get("id") != "CVE-2026-152976":
        problemas.append("cve.id divergente do caso registrado")
    if cve.get("versao_corrigida") is not None:
        problemas.append("versao_corrigida inventada: a fonte não a informa, deve ficar null")
    fonte = dados.get("fonte") or {}
    if not fonte.get("nome") or not fonte.get("data"):
        problemas.append("fonte sem nome/data")
    return problemas


def base_vencida(dados: dict, hoje: date | None = None) -> bool:
    return (hoje or date.today()) > date.fromisoformat(dados["validade_ate"])
