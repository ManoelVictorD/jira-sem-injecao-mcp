"""Ponto de entrada do servidor MCP jira-sem-injecao-mcp.

Uso:
    python -m jira_sem_injecao_mcp                          # stdio (padrão)
    python -m jira_sem_injecao_mcp --transport sse --port 8000
    python -m jira_sem_injecao_mcp --transport streamable-http --port 8000
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="jira-sem-injecao-mcp",
        description="Servidor MCP de consulta Jira/Confluence segura por construção.",
    )
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1", help="Host para sse/streamable-http (padrão: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--version", action="store_true", help="Mostra a versão e sai.")
    args = parser.parse_args(argv)
    if args.version:
        from . import __version__

        print(f"jira-sem-injecao-mcp {__version__}")
        return 0
    if args.transport != "stdio" and args.host not in ("127.0.0.1", "localhost", "::1"):
        print(
            "ERRO: o transporte HTTP/SSE só escuta em localhost por padrão. "
            "Expor na rede exige proxy com autenticação (ver README.md).",
            file=sys.stderr,
        )
        return 2
    if not 1 <= args.port <= 65535:
        print("ERRO: porta fora da faixa 1–65535.", file=sys.stderr)
        return 2
    from .allowlist import AllowlistError, validar_configuracao

    try:
        validar_configuracao()
    except AllowlistError as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    from .server import run

    run(transport=args.transport, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
