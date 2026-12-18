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
