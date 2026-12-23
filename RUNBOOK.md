# Runbook de operação: jira-sem-injecao-mcp : Consulta JiraConfluence que não vaza por injeção

Procedimento derivado do README, dos workflows em `.github/workflows/`,
de `docs/SLO.md` e de `docs/ROLLBACK.md` deste repositório (ESP-20,
resolução 23/12/2026). Nada aqui foi inventado: sem endpoint, contato
ou etapa que o repositório não tenha.

## Escopo

Em 15/12/2026, a CVE-2026-152976 mostrou o mcp-atlassian (0.22.0-0.24.0) aceitando injeção de JQL/CQL que contornava as allowlists de projetos e espaços: o agente lia ticket e documento fora do permitido (análise de mercado de 16/12/2026, base versionada em data/caso.json, válida até 2027-01-17). Allowlist conferida depois de montar a consulta : ou só documentada : não protege nada: a injeção muda a consulta e a conferência lê a consulta já adulterada.

## Subida local

```bash
pip install -e .
python -m pytest -q
```

Os comandos são os scripts reais do repositório; o detalhe de cada um
está no `README.md`. Segredo nunca vai para o repositório nem para
issue pública.

## Publicação

Push na branch principal dispara os workflows: `canary-trava.yml`, `ci.yml`, `frescor-dados.yml`, `fuzz.yml`, `ia-adversarial.yml`, `mutacao.yml`, `pages.yml`, `pre-commit.yml`, `release.yml`, `scorecard.yml`, `secret-scan.yml`, `socket.yml`, `uptime.yml`, `zap.yml`. O workflow `pages.yml` publica o site em https://manoelvictord.github.io/jira-sem-injecao-mcp/ . Não publique com CI vermelho; correção entra pelo fluxo normal.

## Saúde e verificação

Objetivo: demonstração/serviço disponível e íntegro; orçamento de erro mensal de 1% das verificações de uptime (quando há uptime). Detecção: workflow de uptime/console do CI; falha abre alerta e só fecha com recuperação verificada, nunca por silêncio. Recuperação: rollback pela release anterior (docs/ROLLBACK.md); dado local do usuário não é tocado pela recuperação. Confira também a demonstração ou o serviço abrindo, o console
limpo e a suíte verde no commit publicado. Falha de uptime só fecha
com recuperação verificada, nunca por silêncio.

## Incidente

- Registre o observado, o commit em produção e o horário antes de
  corrigir. Correção entra pelo fluxo normal, com CI verde, nunca por
  edição direta no artefato publicado.
- Dado ou resultado errado: reproduza com a entrada informada e
  corrija a regra ou a base com fonte e data, registrando no
  `CHANGELOG.md`.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md`.
- Roteiro geral em `INCIDENT-RESPONSE.md`.

## Rollback

- Identifique a última release/tag boa (GitHub Releases).
- Restaure o artefato dela (Pages: redeploy do commit da tag; serviço: imagem/binário da release) sem tocar dado do usuário.
- Verifique: demonstração abrindo, console limpo, suíte verde no commit restaurado.
- Registre causa e correção no CHANGELOG antes de nova release. Drill: exercitar este roteiro a cada release maior.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.
- Exercite este roteiro a cada release maior, como pede
  `docs/ROLLBACK.md`.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona do repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não ha plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo fora de `SUPPORT.md` e `docs/SLO.md`.
