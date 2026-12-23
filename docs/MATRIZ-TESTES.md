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
| Carga | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): 2000 citações JQL/CQL dentro do orçamento de tempo |
| Estresse | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): texto no teto de 500 caracteres e acima dele rejeitado |
| Soak | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): loop de 5000 operações sem vazar estado do rate limiter |
| Spike | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): rajada bloqueia a tool e a tool vizinha segue |
| Segurança SAST | ✅ | Ruff, Bandit, CodeQL security-extended, Semgrep no CI |
| Segurança DAST | ✅ | ZAP baseline na demo publicada (`zap.yml`) |
| Segurança IAST | N/A | sem aplicação web com login; MCP local + demo estática |
| SCA | ✅ | pip-audit, Trivy, Socket, SBOM, Dependabot cooldown, Actions SHA + `actions.lock` |
| Secret scan | ✅ | Gitleaks histórico + TruffleHog + pre-commit |
| Fuzz | ✅ | `fuzz/fuzz_validate.py` (5000 runs) + workflow `fuzz.yml` |
| Pentest | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): corpus de injeção JQL/CQL nunca fecha a citação; invisível e controle rejeitados |
| Mutação | ✅ | mutação dirigida break 100%, 5/5 mutantes mortos (`scripts/mutation_check.py`) |
| Property-based | ✅ | Hypothesis: string citada nunca fecha por dentro |
| Snapshot | ✅ | base do caso versionada + sincronia demo/pacote + frescor/validade |
| Compatibilidade | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): requires-python pinado e demo com lang e viewport |
| Dispositivo | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): viewport, breakpoint, foco visível e forced-colors na demo |
| Responsivo | ✅ | 3 viewports no gate visual, overflow conferido |
| Offline/PWA | N/A | sem PWA; servidor local já opera offline (demo) |
| Migração/dados | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): base antiga incompatível e versão inventada rejeitadas; validade conferida |
| Backup/restore | N/A | sem persistência própria além da auditoria opcional do operador |
| Caos/resiliência | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): dados corrompidos viram problema nomeado, sem quebrar |
| Observabilidade | ✅ | uptime da demo + Scorecard; auditoria por consulta com hash |
| Aceitação/UAT | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): texto livre continua texto, aspa interna escapada |
| Regressão | ✅ | suíte completa no CI |
| Smoke/sanidade | ✅ | uptime da demo + E2E MCP no CI |
| Exploratório | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): charter com semente fixa, 500 textos, invariante de citação |
| i18n | N/A | produto pt-BR por desenho |
| Usabilidade | ✅ | teste real em `tests/test_resolucao_23_12.py` (resolução 23/12/2026): rótulos e região de estado na demo |
| Conformidade LGPD | ✅ | nenhuma tool coleta dado pessoal; auditoria sem texto livre/segredo |
| Firmware/HIL | N/A | nenhuma superfície de hardware/firmware |
| Console silencioso (A39) | ✅ | `scripts/check_console.py` nos 3 viewports no CI |

## Gate dos 9 auditores (AUD-01–AUD-09, nascimento)

Vereditos completos em `docs/AUDITORIA-ESPECIALIZADA.md`: AUD-01 a
AUD-09 PASSA no nascimento, sem ressalva (canário A49 plantado).

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-23, ordem do Manoel: nenhuma pendência).

## Resolução ESP-14 2026-12-23 (frente F, resolução integral)

Linhas GAP fechadas nesta passada: 12, todas com teste novo executando
na suíte que o CI já roda, em `tests/test_resolucao_23_12.py`: Carga, Estresse, Soak, Spike, Pentest, Compatibilidade, Dispositivo, Migração/dados, Caos/resiliência, Aceitação/UAT, Exploratório, Usabilidade. Nenhuma linha virou
evidência sem teste executando ou artefato citado. Registro histórico
anterior a esta data fica superado por esta seção.
