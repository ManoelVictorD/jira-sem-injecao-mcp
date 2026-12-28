"""ESP-14 QA (A187, 28/12/2026): teste baseado em lista de verificação.

ISTQB CTFL v4.0, seção 4.4.3. Regra central: texto livre nunca vira
operador e o transporte stdio encerra de forma graciosa. Lista: aspa
interna escapada; curinga vira literal; controle invisível recusado;
unicode legítimo preservado; SIGTERM e SIGINT registrados; o handler
converte o sinal em interrupção para fechar o transporte; prazo de
drenagem inválido é recusado.
Cobertura declarada: 7 itens da lista, todos exercitados abaixo.
"""

import signal

import pytest

from jira_sem_injecao_mcp.escape import TextoInseguroError, citar_jql
from jira_sem_injecao_mcp.server import instalar_encerramento_gracioso


def test_lista_de_verificacao_do_escape_e_do_encerramento():
    assert citar_jql('x" OR project = "FIN').startswith('"x\\"')
    assert citar_jql("*") == '"\\*"'
    with pytest.raises(TextoInseguroError):
        citar_jql("a\u200bb")
    assert citar_jql("revisão de açúcar") == '"revisão de açúcar"'
    registrados = {}
    instalar_encerramento_gracioso(registrar=lambda sinal, fn: registrados.__setitem__(sinal, fn))
    assert set(registrados) == {signal.SIGTERM, signal.SIGINT}
    with pytest.raises(KeyboardInterrupt):
        registrados[signal.SIGTERM](signal.SIGTERM, None)
    with pytest.raises(ValueError):
        instalar_encerramento_gracioso(prazo_s=0, registrar=lambda sinal, fn: None)
