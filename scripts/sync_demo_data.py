#!/usr/bin/env python3
"""Sincroniza a base com a demo e com o pacote instalado.

data/caso.json (fonte editável) -> docs/data/caso.json (demo)
e -> src/jira_sem_injecao_mcp/data/caso.json (package-data do wheel).
Uso: python scripts/sync_demo_data.py [--check]
--check só verifica (CI): nenhuma cópia serve dado diferente do servidor.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincroniza a base com a demo e o pacote.")
    parser.add_argument("--check", action="store_true", help="Só verifica, sem copiar.")
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parent.parent
    origem = raiz / "data" / "caso.json"
    destinos = [
        raiz / "docs" / "data" / "caso.json",
        raiz / "src" / "jira_sem_injecao_mcp" / "data" / "caso.json",
    ]
    if args.check:
        for destino in destinos:
            rel = destino.relative_to(raiz)
            if not destino.exists():
                print(f"ERRO: {rel} não existe — rode scripts/sync_demo_data.py")
                return 1
            if origem.read_bytes() != destino.read_bytes():
                print(f"ERRO: {rel} divergente de data/caso.json — rode scripts/sync_demo_data.py")
                return 1
        print("demo e pacote em sincronia com a base")
        return 0
    for destino in destinos:
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem, destino)
        print(f"copiado: {origem} -> {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
