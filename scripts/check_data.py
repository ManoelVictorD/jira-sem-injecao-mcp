#!/usr/bin/env python3
"""Valida a base do caso (esquema, fonte, validade, invariante, meta)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from jira_sem_injecao_mcp.caso import validar_caso  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida a base do jira-sem-injecao-mcp.")
    parser.add_argument("--data-dir", default="data")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    try:
        dados = json.loads((data_dir / "caso.json").read_text(encoding="utf-8"))
        meta = json.loads((data_dir / "caso.meta.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"ERRO: {e}")
        return 1
    problemas = validar_caso(dados)
    if meta.get("versao") != dados.get("versao"):
        problemas.append("versão divergente entre caso e meta")
    if meta.get("validade_ate") != dados.get("validade_ate"):
        problemas.append("validade divergente entre caso e meta")
    if problemas:
        print(f"base INVÁLIDA ({len(problemas)} problema(s)):")
        for problema in problemas:
            print(f"  - {problema}")
        return 1
    print(f"base OK: versão {dados['versao']}, {dados['cve']['id']}, válida até {dados['validade_ate']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
