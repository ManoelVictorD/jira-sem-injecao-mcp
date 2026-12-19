# Auditoria especializada — AUD-01 a AUD-09 (baseline A98–A106)

Nascimento em 18/12/2026 (lote GitHub 18/12, row 3819). Evidência
conferida localmente antes do push e re-verificada no CI do HEAD
publicado: 72 testes, coverage 88,16% (ratchet 88), mutação 5/5,
axe 0 critical/serious, regressão visual 0,0000% local nos 3
viewports com screenshots olhados, console zero, perf 19.741/22.702
bytes, canário A49 plantado (URL nunca acessada).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Funil de consulta em azul índigo + ciano gelo, gargalos que estreitam, logo funil geométrico; diferenciação estrutural do irmão MCP (ficha marrom-café); paleta Armadaine ausente por teste; tokens + `docs/DESIGN.md` |
| AUD-02 Layout visual | PASSA | Screenshots desktop 1440×900, tablet 768×1024 e mobile 390×844 olhados: zero sobreposição, zero corte, zero overflow; baselines versionadas |
| AUD-03 UX/navegação | PASSA | Tarefa principal (intenção → JQL → veredito) + ataques prontos executados nos 3 viewports pelo console-check; estados aguardando/permitido/bloqueado/vazio nomeados |
| AUD-04 Acessibilidade/performance | PASSA | Axe-core 0 violações; budget medido com ratchet; foco visível, reduced-motion, contraste AA nos tokens |
| AUD-05 Front-end | PASSA | Sem `innerHTML` (teste trava), console zero, UI ≤ 500 linhas/arquivo, texto só por `textContent`, dados extremos com quebra segura |
| AUD-06 Back-end | PASSA | Intenção fechada Pydantic, allowlist em código antes de montar, escape por contexto, chave disfarçada rejeitada, credencial só por ambiente, auditoria sem segredo, rate limit e tetos; adversário verde |
| AUD-07 Full-stack | PASSA | E2E MCP real stdio + Streamable HTTP loopback, demo espelhando a lógica sobre a mesma base sincronizada, frescor com validade |
| AUD-08 Arsenal/referências | PASSA | Referência→decisão→evidência em `docs/ARSENAL-2026-12-18.md` (CVE, gramática JQL/CQL, baseline MCP, OWASP, template de nascimento) |
| AUD-09 Cético independente | PASSA | Refutação tentada: OR/aspas/comentário/curinga/unicode disfarçado/projeto fora — todos viram texto citado ou bloqueio com auditoria; propriedade Hypothesis prova que a string nunca fecha por dentro; versão corrigida do CVE fica `null`, nunca inventada |

## Passada cética independente — 18/12/2026 05:30 (-03)

Auditor diferente do construtor, sem herdar veredito, sobre o HEAD
`cb0bd83` e a demo ao vivo (bytes frescos de manoelvictord.github.io).
Screenshots frescos 1440/768/390 olhados com rubrica: nenhum achado
geométrico; funil índigo/ciano claro com gargalos, sem gêmeo com a cela
escura do outro repo da frente. Console zero nos 3 viewports, overflow
horizontal zero. **AUD-04 reprovado e corrigido na mesma passada:** axe
em navegador real apontou `color-contrast` serious no `.kicker`
(`#0e7c96` sobre `--fundo` = 4,36:1, exigido 4,5:1) — o axe do repo roda
em jsdom com contraste desligado e o DESIGN.md afirmava AA só sobre
branco. Correção: token `--ciano-500` para `#0c6e86` (5,28:1 sobre o
fundo, 5,85:1 sobre branco), DESIGN.md corrigido e regressão
`test_contraste_ciano_aa_sobre_fundo_e_superficie` calculando o
contraste dos tokens reais. Re-verificação: axe 0 violações em navegador
real, regressão visual 0,0000% nos 3 viewports, suíte completa 74/74.
Refutações tentadas: texto `" OR project = FIN --` no funil entrou
escapado entre aspas (texto literal, projeto continua SUP); leitura de
`cliente.py` (base URL só do operador, https, sem userinfo, teto de
resposta, erro sem segredo); suíte adversária/E2E MCP na suíte completa.
AUD-08: elos de `docs/ARSENAL-2026-12-18.md` conferidos contra o código.
Vereditos finais AUD-01..09: PASSA (todos), com a correção acima neste
commit.

## Onda G4 2026-12-19 — classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: workflow CI estava disabled_manually e foi reativado via API (PUT actions/workflows/<id>/enable) antes deste push; matriz CodeQL javascript-typescript+python no job codeql do ci.yml (category por linguagem, build-mode none, security-extended).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.
