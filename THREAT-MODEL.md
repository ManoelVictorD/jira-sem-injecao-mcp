# Modelo de ameaças — jira-sem-injecao-mcp

## Ativo e fronteira

O ativo é o **perímetro de leitura** do Jira/Confluence: o agente só pode ler ticket/documento dos projetos e espaços da allowlist, mesmo sob prompt injection, texto hostil de terceiro ou agente descontrolado. Fronteiras: (1) entrada do agente (intenção), (2) API Atlassian (credencial do operador), (3) saída para o modelo (resumo/título de terceiros), (4) demo estática no navegador.

## Ameaças e controles

| Ameaça | Controle | Evidência |
|---|---|---|
| Injeção JQL/CQL por texto livre (`OR`, fechar aspas, comentário) — CVE-2026-152976 | Servidor monta a consulta; texto sempre citado/escapado por contexto; sem campo de consulta pronta | `escape.py`, `construtor.py`, testes adversariais + propriedade Hypothesis |
| Allowlist contornada por chave disfarçada (unicode homóglifo, operador, espaço) | Formato fechado A–Z0–9_, ASCII obrigatório, rejeição sem normalização para dentro; conferência sobre a intenção, antes de montar | `allowlist.py`, testes de disfarce |
| Enum/ordenação adulterados virando sintaxe | Enum fechado validado; ordenação sai de tabela interna, nunca do texto do agente | `validation.py`, `construtor.py` |
| Credencial vazada (log, auditoria, resposta, repo) | Só por ambiente; auditoria com hash, sem texto livre/segredo; URL com credencial rejeitada; Gitleaks + TruffleHog + secret scanning | `cliente.py`, `auditoria.py`, CI |
| Prompt injection via resumo de ticket/título de página | Saída marcada como dado (M4), linhas com cara de ordem citadas | `sanitize.py`, testes adversariais |
| Agente em rajada / resposta gigante | Rate limit por tool (M2, 120/min), limite de itens 1–100, teto de resposta e de leitura da API (1 MB) | `rate_limit.py`, `tools.py`, `cliente.py` |
| Exposição de rede do servidor MCP | HTTP/SSE só em loopback, fail-closed; stdio é o padrão | `server.py`, `__main__.py`, E2E |
| SSRF pela base URL | Base só por ambiente do operador (nunca da tool), https obrigatório, sem userinfo; tool não aceita URL | `cliente.py` |
| TOCTOU no arquivo de auditoria | `O_APPEND|O_CREAT|O_NOFOLLOW`, permissão 0600 na criação | `auditoria.py`, teste de permissão |
| XSS na demo / clique em link forjado | CSP `default-src 'self'`, `base-uri 'none'`, texto só por `textContent`, zero `innerHTML` (teste trava) | `docs/`, `test_elevacao.py`, axe |
| Base do caso adulterada ou vencida afirmando fato falso | Invariante validada na carga/CI (versão corrigida null), validade com frescor agendado | `caso.py`, `check_data.py`, `check_frescor.py` |
| Supply chain (dependência/Action comprometida) | Pins exatos, pip-audit/Trivy/Socket/SBOM, Actions por SHA + `actions.lock`, Dependabot com cooldown | CI, `dependabot.yml` |

## Fora de escopo / N/A justificado

- Escrita no Jira/Confluence: superfície inexistente por desenho (só leitura); nenhuma tool cria/edita ticket ou página.
- Autenticação de usuário final: servidor local do operador; exposição em rede exige proxy com autenticação (documentado), não é modo suportado direto.
- Firmware/hardware, app mobile/desktop empacotado: superfície inexistente.

## Canário A49

Canário de detecção plantado em 18/12/2026: https://2qaoeynapm5bts7wy86sygzcg.canarytokens.com/ — presente também no README, conferido por leitura de arquivo pela trava `canary-trava`; a URL nunca é acessada pela automação. Acesso indica leitura indevida do repositório fora do fluxo esperado e alerta o mantenedor.
