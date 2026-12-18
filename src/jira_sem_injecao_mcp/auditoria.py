"""Auditoria por consulta, sem segredo e sem texto livre.

Cada tentativa (aceita ou bloqueada) registra: instante UTC,
ferramenta, chaves conferidas, veredito e o hash SHA-256 truncado da
consulta montada (ou do motivo do bloqueio). Texto livre, credencial
e resposta da API nunca entram no registro — auditoria não pode virar
o vazamento que ela deveria provar que não houve.

Destino opcional por ambiente ``CONSULTA_AUDITORIA_ARQUIVO``: append
com ``O_APPEND|O_CREAT`` e permissão 0600 na criação, sem seguir
symlink (``O_NOFOLLOW`` onde existe) — sem janela TOCTOU de troca de
arquivo entre conferir e escrever.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
from collections import deque
from datetime import UTC, datetime

_MAXIMO_MEMORIA = 200
_REGISTROS: deque[dict] = deque(maxlen=_MAXIMO_MEMORIA)
_LOCK = threading.Lock()


def _hash(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


def registrar(ferramenta: str, chaves: list[str], veredito: str, detalhe: str) -> dict:
    """Registra uma tentativa e devolve o registro (sem segredo)."""
    registro = {
        "instante_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "ferramenta": ferramenta,
        "chaves": list(chaves)[:10],
        "veredito": veredito,
        "hash": _hash(detalhe),
    }
    with _LOCK:
        _REGISTROS.append(registro)
    caminho = os.environ.get("CONSULTA_AUDITORIA_ARQUIVO", "").strip()
    if caminho:
        _anexar_arquivo(caminho, registro)
    return registro


def _anexar_arquivo(caminho: str, registro: dict) -> None:
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(caminho, flags, 0o600)
    try:
        os.write(fd, (json.dumps(registro, ensure_ascii=False) + "\n").encode("utf-8"))
    finally:
        os.close(fd)


def listar(limite: int = 20) -> list[dict]:
    with _LOCK:
        registros = list(_REGISTROS)
    return registros[-max(1, min(limite, _MAXIMO_MEMORIA)) :]


def limpar() -> None:
    """Limpa a memória de auditoria (uso em testes)."""
    with _LOCK:
        _REGISTROS.clear()
