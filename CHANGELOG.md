# Changelog — jira-sem-injecao-mcp

## 1.0.0 — 2026-12-18

- Nascimento no lote GitHub 18/12/2026 (Servidores MCP, painel row 3819, aprovado pelo Manoel em 16/12/2026 às 18:33).
- Caso de referência versionado `2026.12.18` (válido até 2027-01-17), só da análise de mercado de 16/12/2026: CVE-2026-152976 (mcp-atlassian 0.22.0–0.24.0, divulgada em 15/12/2026), injeção JQL/CQL contornando allowlists de projetos e espaços. Versão corrigida e severidade não informadas pela fonte: `null` declarado, nunca inventado.
- 7 tools MCP (stdio, SSE e Streamable HTTP em localhost): montar JQL/CQL da intenção, buscar no Jira/Confluence (API real por ambiente ou mock demo rotulado), allowlist vigente, explicação do caso e auditoria sem segredo.
- Escape por contexto (aspas, barra, curingas, controle/invisível rejeitados), allowlist em código sobre a intenção antes de montar, chave disfarçada rejeitada, enum fechado, rate limit, teto de resposta e saída marcada como dado.
- Demo no GitHub Pages com identidade própria (funil de consulta em azul índigo e ciano gelo): intenção → JQL gerada → veredito da allowlist, com ataques prontos bloqueados/escapados e auditoria visível.
- Nascimento com o piso completo: coverage com threshold medido, mutação dirigida com break 100% agendada, axe, regressão visual nos 3 viewports com baselines olhadas, performance budget, frescor da base, sem `innerHTML`, tokens + DESIGN.md, estados completos, gate visual + axe + console zero.
- Canário A49 plantado no nascimento (README + THREAT-MODEL, URL nunca acessada); trava `canary-trava` verde.
