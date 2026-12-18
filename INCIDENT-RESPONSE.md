# Resposta a incidente — jira-sem-injecao-mcp

1. **Conter:** revogar o token Atlassian do operador (a credencial é dele, só por ambiente — nada a revogar no repositório) e, se a allowlist foi o problema, restringir `JIRA_PROJETOS_PERMITIDOS`/`CONFLUENCE_ESPACOS_PERMITIDOS` e reiniciar o servidor.
2. **Preservar evidência:** guardar a auditoria (`consulta_auditoria` e/ou arquivo `CONSULTA_AUDITORIA_ARQUIVO`): instante, ferramenta, chaves, veredito e hash — sem segredo por desenho.
3. **Diagnosticar:** reproduzir a intenção que vazou como teste adversarial antes de corrigir; escape/allowlist são o coração — correção sem teste que falhava antes não fecha incidente.
4. **Corrigir e re-verificar:** suíte completa + mutação dirigida + E2E MCP; publicar nova versão e registrar no `CHANGELOG.md`.
5. **Comunicar:** se houve leitura fora da allowlist em instalação real, avisar os operadores afetados com o que a auditoria prova (e o que ela não prova).
6. **Canário A49 disparou:** tratar como leitura indevida do repositório; revisar acessos e rotacionar qualquer segredo que tenha estado perto do repo (por desenho, nenhum deveria estar).
