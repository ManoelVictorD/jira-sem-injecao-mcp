#!/usr/bin/env python3
"""Versiona a base do caso: nova versão + validade + meta (offline).

Uso: python scripts/update_caso.py --nova-versao AAAA.MM.DD \
       --validade-ate AAAA-MM-DD --notas "..."
Antes: edite data/caso.json só com fato de fonte verificável (nunca
invente versão corrigida/severidade), depois check_data + sync_demo_data.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from jira_sem_injecao_mcp.caso import validar_caso  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Versiona a base do jira-sem-injecao-mcp.")
    parser.add_argument("--nova-versao", required=True)
    parser.add_argument("--validade-ate", required=True)
    parser.add_argument("--notas", default="")
    args = parser.parse_args()
    date.fromisoformat(args.validade_ate)
    raiz = Path(__file__).resolve().parent.parent
    caso_path = raiz / "data" / "caso.json"
    meta_path = raiz / "data" / "caso.meta.json"
    dados = json.loads(caso_path.read_text(encoding="utf-8"))
    meta_antigo = json.loads(meta_path.read_text(encoding="utf-8"))
    dados["versao"] = args.nova_versao
    dados["gerado_em"] = date.today().isoformat()
    dados["validade_ate"] = args.validade_ate
    problemas = validar_caso(dados)
    if problemas:
        print("base inválida, não versiono: " + "; ".join(problemas))
        return 1
    meta = {
        "versao": args.nova_versao,
        "validade_ate": args.validade_ate,
        "fontes": [dados["fonte"]],
        "invariante": meta_antigo.get("invariante", ""),
        "diff": {"anterior": meta_antigo.get("versao"), "notas": args.notas},
    }
    caso_path.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"base versionada: {args.nova_versao}, válida até {args.validade_ate}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
