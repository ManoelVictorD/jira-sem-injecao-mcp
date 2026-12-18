#!/usr/bin/env python3
"""Mutação dirigida: mutantes nomeados nos módulos críticos têm que ser
mortos pela suíte alvo (break 100%). Workflow agendado semanal + manual.
Roda em cópias temporárias; o repo não é tocado."""

import os
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THRESHOLDS = {"break": 100}
COPIAR = ["src", "tests", "data", "docs", "scripts", "pyproject.toml"]
TEST_CMD = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"] + [
    "tests/test_escape_allowlist.py",
    "tests/test_construtor_tools.py",
    "tests/test_adversarial.py",
]
MUTANTES = [
    [
        "src/jira_sem_injecao_mcp/escape.py",
        "saida.append('\\\\\"')",
        "saida.append('\"')",
        "aspa interna sem escape fecha a string",
    ],
    [
        "src/jira_sem_injecao_mcp/allowlist.py",
        "if fora:",
        "if False:",
        "projeto fora da allowlist passa",
    ],
    [
        "src/jira_sem_injecao_mcp/escape.py",
        'elif curingas and ch in "*?":',
        "elif False:",
        "curinga vira padrão de busca total",
    ],
    [
        "src/jira_sem_injecao_mcp/sanitize.py",
        'lines.append("> " + line)',
        "lines.append(line)",
        "instrução injetada sem citação",
    ],
    [
        "src/jira_sem_injecao_mcp/validation.py",
        "if not 1 <= v <= LIMITE_MAX:",
        "if not 1 <= v <= LIMITE_MAX * 100:",
        "limite sem teto",
    ],
]


def main():
    vivos = []
    for arquivo, original, mutado, descricao in MUTANTES:
        with tempfile.TemporaryDirectory() as tmp:
            for nome in COPIAR:
                origem = os.path.join(RAIZ, nome)
                if os.path.isdir(origem):
                    shutil.copytree(
                        origem, os.path.join(tmp, nome), ignore=shutil.ignore_patterns("__pycache__", "node_modules")
                    )
                elif os.path.exists(origem):
                    shutil.copy(origem, os.path.join(tmp, nome))
            alvo = os.path.join(tmp, arquivo)
            fonte = open(alvo, encoding="utf-8").read()
            if original not in fonte:
                print(f"ERRO: trecho não encontrado em {arquivo}: {original!r}")
                return 2
            open(alvo, "w", encoding="utf-8").write(fonte.replace(original, mutado, 1))
            env = dict(os.environ, PYTHONPATH=os.path.join(tmp, "src"))
            proc = subprocess.run(TEST_CMD, cwd=tmp, capture_output=True, text=True, timeout=600, env=env)  # noqa: S603
            morto = proc.returncode != 0
            print(f"{'MORTO' if morto else 'VIVO '} — {descricao}")
            if not morto:
                vivos.append(descricao)
    score = round((len(MUTANTES) - len(vivos)) / len(MUTANTES) * 100)
    print(f"mutation score {score}% (break {THRESHOLDS['break']}%)")
    if score < THRESHOLDS["break"]:
        print(f"FALHA: {len(vivos)} mutante(s) vivo(s).")
        return 1
    print(f"OK: {len(MUTANTES)}/{len(MUTANTES)} mutantes mortos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
