# SLO e recuperação — jira-sem-injecao-mcp — Consulta Jira/Confluence que não vaza por injeção

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Uma pessoa só é chamada com urgência, ação possível e impacto visível
presentes juntos. Para este servidor, isso significa: consulta que
alcança projeto ou espaço fora da lista permitida, porque o funil
existe exatamente para impedir esse vazamento; texto de issue que
consegue virar instrução e mudar o destino da consulta seguinte; ou
credencial do Jira aparecendo em log, erro ou trilha de auditoria. Os
três pedem corte imediato de quem mantém a instância. Já fila de CI,
captura visual instável e aviso de dependência sem exploração
conhecida aguardam em registro a revisão normal, pois chamado sem
decisão possível só desgasta a atenção de quem precisará agir no
vazamento de verdade.
