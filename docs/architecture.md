# Arquitetura — jira-sem-injecao-mcp

## Fluxo

```text
agente ──intenção estruturada──▶ validation.py (esquema fechado, enum, tetos)
                                      │
                                      ▼
                              allowlist.py (formato fechado + lista, em código)
                                      │  fora → erro claro + auditoria "bloqueado"
                                      ▼
                              construtor.py + escape.py (JQL/CQL montada, texto citado)
                                      │
                                      ▼
                              cliente.py (API Atlassian por ambiente OU mock demo)
                                      │
                                      ▼
                              sanitize.py (M4: saída é dado) ──▶ agente
                              auditoria.py registra veredito + hash (sem segredo)
```

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `validation.py` | Esquema fechado da intenção (M1): enum, tetos, `extra="forbid"` |
| `allowlist.py` | Chaves permitidas por ambiente; formato fechado anti-disfarce |
| `escape.py` | Escape de texto livre por contexto JQL/CQL |
| `construtor.py` | Monta JQL/CQL só de enum interno + texto citado |
| `cliente.py` | API real (https, credencial por ambiente, teto de leitura) ou mock demo rotulado |
| `auditoria.py` | Registro por tentativa: veredito + hash, arquivo 0600 sem symlink |
| `tools.py` | Lógica das 7 tools: rate limit (M2), teto (M3), sanitização (M4) |
| `server.py` / `__main__.py` | MCP stdio/SSE/Streamable HTTP, loopback fail-closed |
| `caso.py` | Base versionada do caso CVE com fonte, validade e invariante |
| `rate_limit.py` / `sanitize.py` | M2/M4 |

## Decisões

- **Intenção, nunca consulta:** remover o campo de JQL/CQL pronta elimina a classe inteira de injeção, em vez de filtrar sintaxe hostil (filtro sempre perde para a próxima variação).
- **Allowlist antes de montar:** conferir a consulta montada é conferir o artefato já adulterável; conferir a intenção é conferir a decisão.
- **Rejeitar disfarce, não normalizar:** normalizar chave unicode para dentro da lista é o bypass clássico; formato fechado + rejeição é auditável.
- **Demo espelha o servidor:** a página no Pages roda a mesma lógica de escape/allowlist no navegador, com dados fictícios rotulados — o visitante testa o funil sem instalar nada.
- **Sem escrita:** só leitura por desenho; superfície de dano mínima.
