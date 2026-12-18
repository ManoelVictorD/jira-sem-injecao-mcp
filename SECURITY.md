# Política de Segurança — jira-sem-injecao-mcp

## Reportar vulnerabilidade

Use o **Private Vulnerability Reporting** deste repositório (aba Security → Report a vulnerability) ou escreva para victorduarterabelo@gmail.com. Não abra issue pública com detalhe explorável antes da correção. Resposta inicial em até 7 dias.

## Escopo e desenho

- Servidor MCP local (stdio; HTTP/SSE só em localhost). Nenhuma tool aceita JQL/CQL pronta, comando ou URL: o agente entrega intenção estruturada e o servidor monta a consulta com escape por contexto e allowlist imposta em código antes da API.
- Credenciais só por ambiente (`JIRA_EMAIL`, `JIRA_API_TOKEN`), nunca versionadas, registradas em auditoria ou devolvidas em resposta. Sem credencial, modo demo com dados fictícios rotulados e nenhuma chamada de rede. Com credencial real, allowlist explícita (`JIRA_PROJETOS_PERMITIDOS`/`CONFLUENCE_ESPACOS_PERMITIDOS`) é obrigatória — sem ela o servidor não sobe (fail-closed). HTTP/SSE só em loopback, com validação declarada de Host/Origin anti DNS-rebinding.
- Validação de entrada por tool (M1), rate limit (M2), teto de resposta (M3) e saída marcada como dado/sanitizada contra prompt injection (M4).
- Auditoria por consulta sem segredo e sem texto livre (hash da consulta); arquivo opcional com append 0600 sem seguir symlink.
- Dependências pinadas e auditadas no CI (pip-audit, Trivy, Socket, Dependabot com cooldown); Actions fixadas por SHA com lockfile verificado.

## Versões suportadas

A versão mais recente da branch `main` e a base do caso mais recente (`data/caso.json`, dentro da validade). Correção de segurança sai como nova versão, com a base revalidada.
