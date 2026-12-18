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
| Exposição de rede do servidor MCP / DNS rebinding | HTTP/SSE só em loopback, fail-closed; Host/Origin de loopback declarados em código (`transport_security` explícito — o padrão do SDK desliga a validação); Origin estranha 403, Host estranho 421; stdio é o padrão | `server.py`, `__main__.py`, E2E com Origin/Host estranhos |
| Allowlist demo valendo com credencial real (operador esquece a allowlist e expõe projeto real `SUP`/`DEV`/`OPS`) | Credencial real (base URL/token) sem allowlist explícita = servidor não sobe e tools de busca recusam; demo só sem credencial | `allowlist.py`, `__main__.py`, testes de fail-closed |
| SSRF pela base URL | Base só por ambiente do operador (nunca da tool), https obrigatório, sem userinfo; tool não aceita URL | `cliente.py` |
| TOCTOU no arquivo de auditoria | `O_APPEND|O_CREAT|O_NOFOLLOW`, permissão 0600 na criação | `auditoria.py`, teste de permissão |
| XSS na demo / clique em link forjado | CSP `default-src 'self'`, `base-uri 'none'`, texto só por `textContent`, zero `innerHTML` (teste trava) | `docs/`, `test_elevacao.py`, axe |
| Base do caso adulterada ou vencida afirmando fato falso | Invariante validada na carga/CI (versão corrigida null), validade com frescor agendado | `caso.py`, `check_data.py`, `check_frescor.py` |
| Supply chain (dependência/Action comprometida) | Pins exatos, pip-audit/Trivy/Socket/SBOM, Actions por SHA + `actions.lock`, Dependabot com cooldown | CI, `dependabot.yml` |

## Fora de escopo / N/A justificado

- Escrita no Jira/Confluence: superfície inexistente por desenho (só leitura); nenhuma tool cria/edita ticket ou página.
- Autenticação de usuário final: servidor local do operador; exposição em rede exige proxy com autenticação (documentado), não é modo suportado direto.
- Firmware/hardware, app mobile/desktop empacotado: superfície inexistente.

## Cobertura por catálogo (A57–A64)

- **A57 catálogo de ameaças:** superfície = servidor MCP local (stdio; HTTP/SSE só loopback), API Atlassian com credencial do operador, saída para o modelo e demo estática. Linhas aplicáveis na tabela acima (injeção JQL/CQL, allowlist disfarçada, credencial, prompt injection, SSRF, TOCTOU, XSS da demo); escrita no Jira/Confluence = N/A por superfície inexistente. Cobertura absoluta não é declarada; gap nomeado vira correção na mesma passada.
- **A58 ASVS:** aplicável à fronteira de API/credencial (validação de entrada fechada, escape por contexto, segredo só por ambiente, rate limit, loopback fail-closed); autenticação de usuário final e sessão web = N/A por superfície inexistente (servidor local do operador).
- **A59 LLM/agente/MCP:** superfície central do projeto — agente entrega só intenção estruturada, servidor monta JQL/CQL, allowlist conferida em código antes da API, saída de terceiros marcada como dado (anti prompt injection), rate limit por tool e tetos de resposta; testes adversariais e de propriedade cobrem o funil.
- **A60 KEV ∩ inventário:** SBOM SPDX (Syft) no CI + Dependabot, pip-audit e Trivy cobrem o inventário Python/npm da demo; cruzamento diário com o feed KEV é rotina da conta.
- **A61 SLSA/proveniência:** sem release binária pública (pacote Python a partir do commit, demo via Pages); SBOM como artefato do CI. Proveniência de release = N/A enquanto não houver release.
- **A62 cloud/K8s/IoT/mobile/desktop:** N/A — servidor local do operador e demo web estática; nenhum contêiner orquestrado, app nativo ou dispositivo embarcado. Exposição em rede só atrás de proxy com autenticação, fora do modo suportado direto.
- **A63 humano:** operador sob pressão pode colar credencial onde não deve — credencial só por ambiente, nunca em log/auditoria/resposta, demo com dados fictícios rotulados e nenhum pedido de segredo na página; contato em `SECURITY.md` e `security.txt`.
- **A64 detecção/resposta exercitada:** `INCIDENT-RESPONSE.md`; auditoria com hash de cada consulta, uptime e ZAP agendados, canário A49 plantado em 18/12/2026 com trava; vazamento de allowlist (CVE-2026-152976) é o cenário exercitado número 1, com base do caso sob frescor agendado.

## Canário A49

Canário de detecção plantado em 18/12/2026: https://2qaoeynapm5bts7wy86sygzcg.canarytokens.com/ — presente também no README, conferido por leitura de arquivo pela trava `canary-trava`; a URL nunca é acessada pela automação. Acesso indica leitura indevida do repositório fora do fluxo esperado e alerta o mantenedor.
