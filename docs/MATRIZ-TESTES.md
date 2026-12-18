# Matriz de testes — jira-sem-injecao-mcp (A65)

72 testes automatizados expandidos dos `parametrize` (escape/allowlist,
construtor/tools, adversário, servidor/cliente, E2E MCP real e
elevação), coverage medido **88,16%** com `fail_under = 88` (ratchet;
meta ≥ 90).

Regra: camada só é declarada com evidência localizável (arquivo de
teste, job de CI ou leitura ao vivo); o resto é **GAP** nomeado ou
**N/A** por superfície inexistente — nunca por improbabilidade.

| Camada | Estado | Evidência / justificativa |
|---|---|---|
| Unidade | ✅ | escape, allowlist, construtor, validação, auditoria, caso |
| Componente | ✅ | tools via lógica pura + registro no SDK |
| Integração | ✅ | handshake MCP real com cliente do SDK (`tests/test_e2e_mcp.py`) |
| Contrato/API | ✅ | schema Pydantic `extra="forbid"`; E2E confere ausência de campo jql/cql/token |
| Sistema | ✅ | Streamable HTTP em localhost ponta a ponta no E2E |
| E2E/UI | ✅ | demo com console-check + interação (válida/ataque/bloqueio) nos 3 viewports |
| Acessibilidade | ✅ | axe-core real (`scripts/axe-check.mjs`, 0 critical/serious) + foco visível |
| Visual/regressão | ✅ | baselines 1440×900/768×1024/390×844 versionadas e olhadas, diff no CI |
| Performance | ✅ | budget de bytes da demo (19.741 medidos, teto 22.702) + rate limit testado |
| Carga | GAP nomeado | sem teste de carga dedicado (servidor local, sem SLO público) |
| Estresse | GAP nomeado | rajada coberta no rate limit; sem estresse além dele |
| Soak | GAP nomeado | sem soak de longa duração |
| Spike | GAP nomeado | sem pico súbito além da rajada do rate limit |
| Segurança SAST | ✅ | Ruff, Bandit, CodeQL security-extended, Semgrep no CI |
| Segurança DAST | ✅ | ZAP baseline na demo publicada (`zap.yml`) |
| Segurança IAST | N/A | sem aplicação web com login; MCP local + demo estática |
| SCA | ✅ | pip-audit, Trivy, Socket, SBOM, Dependabot cooldown, Actions SHA + `actions.lock` |
| Secret scan | ✅ | Gitleaks histórico + TruffleHog + pre-commit |
| Fuzz | ✅ | `fuzz/fuzz_validate.py` (5000 runs) + workflow `fuzz.yml` |
| Pentest | GAP nomeado | sem pentest dedicado; adversário de injeção/disfarce testado |
| Mutação | ✅ | mutação dirigida break 100%, 5/5 mutantes mortos (`scripts/mutation_check.py`) |
| Property-based | ✅ | Hypothesis: string citada nunca fecha por dentro |
| Snapshot | ✅ | base do caso versionada + sincronia demo/pacote + frescor/validade |
| Compatibilidade | GAP nomeado | Python 3.12 pinado; sem matriz de clientes MCP/navegadores |
| Dispositivo | GAP nomeado | demo sem teste em dispositivo real |
| Responsivo | ✅ | 3 viewports no gate visual, overflow conferido |
| Offline/PWA | N/A | sem PWA; servidor local já opera offline (demo) |
| Migração/dados | GAP nomeado | troca de versão da base sem teste de migração automatizado |
| Backup/restore | N/A | sem persistência própria além da auditoria opcional do operador |
| Caos/resiliência | GAP nomeado | sem injeção de falha; API fora vira erro claro testado por mock |
| Observabilidade | ✅ | uptime da demo + Scorecard; auditoria por consulta com hash |
| Aceitação/UAT | GAP nomeado | sem UAT formal; invariante texto-nunca-sintaxe testada |
| Regressão | ✅ | suíte completa no CI |
| Smoke/sanidade | ✅ | uptime da demo + E2E MCP no CI |
| Exploratório | GAP nomeado | sem sessão charter registrada |
| i18n | N/A | produto pt-BR por desenho |
| Usabilidade | GAP nomeado | sem teste com usuário/modelo real além do E2E |
| Conformidade LGPD | ✅ | nenhuma tool coleta dado pessoal; auditoria sem texto livre/segredo |
| Firmware/HIL | N/A | nenhuma superfície de hardware/firmware |
| Console silencioso (A39) | ✅ | `scripts/check_console.py` nos 3 viewports no CI |

## Gate dos 9 auditores (AUD-01–AUD-09, nascimento)

Vereditos completos em `docs/AUDITORIA-ESPECIALIZADA.md`: AUD-01 a
AUD-09 PASSA no nascimento, sem ressalva (canário A49 plantado).
