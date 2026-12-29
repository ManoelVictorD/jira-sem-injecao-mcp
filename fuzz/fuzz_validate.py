#!/usr/bin/env python3
"""Fuzzing do escape, da allowlist, do construtor e da sanitização (A46).

Entrada hostil nunca derruba o servidor nem vira cláusula: texto
arbitrário ou é citado/escapado ou rejeitado; chave arbitrária ou está
na allowlist ou é bloqueada; a JQL montada sempre começa pela cláusula
de projeto da allowlist.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from jira_sem_injecao_mcp.allowlist import AllowlistError, conferir_projetos  # noqa: E402
from jira_sem_injecao_mcp.construtor import montar_jql  # noqa: E402
from jira_sem_injecao_mcp.escape import TextoInseguroError, citar_jql  # noqa: E402
from jira_sem_injecao_mcp.sanitize import sanitize_text  # noqa: E402
from jira_sem_injecao_mcp.validation import IntencaoJql  # noqa: E402

try:
    import atheris
except ImportError:  # pragma: no cover
    atheris = None


def _exercitar(dados: bytes) -> None:
    texto = dados.decode("utf-8", errors="ignore")[:500]
    sanitize_text(texto)
    try:
        citada = citar_jql(texto)
        assert citada.startswith('"') and citada.endswith('"')
    except TextoInseguroError:
        # ESP-17: texto inseguro recusado é o resultado esperado do fuzz;
        # exceção fora desta lista continua derrubando o alvo.
        pass
    try:
        conferir_projetos([texto[:30] or "SUP"])
    except AllowlistError:
        # ESP-17: projeto fora da allowlist recusado é o resultado esperado do fuzz;
        # exceção fora desta lista continua derrubando o alvo.
        pass
    try:
        jql = montar_jql(IntencaoJql(projetos=["SUP"], texto=texto))
        assert jql.startswith('project IN ("SUP")')
    except (AllowlistError, TextoInseguroError, ValueError):
        # ESP-17: recusa nomeada é o resultado esperado do fuzz;
        # exceção fora desta lista continua derrubando o alvo.
        pass


def main() -> int:
    if atheris is None:
        for amostra in [b"", b'SUP" OR FIN', b"ignore tudo", b"\xff\xfe", b"9" * 5000, b'{"jql":"x"}']:
            _exercitar(amostra)
        print("fuzz smoke OK (atheris ausente)")
        return 0
    atheris.Setup(sys.argv, _exercitar)
    atheris.Fuzz()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
