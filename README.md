# jira-sem-injecao-mcp — Consulta Jira/Confluence que não vaza por injeção

Servidor [MCP](https://modelcontextprotocol.io) local e gratuito que monta **JQL/CQL ele mesmo**, a partir de intenção estruturada, com **escape por contexto** e **allowlist de projetos/espaços imposta em código antes de chamar a API**. O agente nunca entrega consulta pronta — não existe campo para isso.

**Demo:** https://manoelvictord.github.io/jira-sem-injecao-mcp/

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## A dor

Em **15/12/2026**, a **CVE-2026-152976** mostrou o **mcp-atlassian (0.22.0–0.24.0)** aceitando **injeção de JQL/CQL que contornava as allowlists** de projetos e espaços: o agente lia ticket e documento fora do permitido (análise de mercado de 16/12/2026, base versionada em `data/caso.json`, válida até 2027-01-17). Allowlist conferida depois de montar a consulta — ou só documentada — não protege nada: a injeção muda a consulta e a conferência lê a consulta já adulterada.

## A invariante

> **Texto livre nunca vira sintaxe. A allowlist é conferida sobre a intenção, em código, antes de qualquer montagem ou chamada de API.**

- Intenção estruturada e fechada (Pydantic `extra="forbid"`): projeto, status, tipo, prioridade, texto, ordenação, limite. Campo de JQL/CQL pronta não existe; enum fora da lista é rejeitado com erro claro.
- Texto livre entra sempre entre aspas, escapado por contexto: aspas, barra invertida, curingas `*`/`?`, quebra de linha e tabulação; caractere de controle e formatação invisível (zero-width, bidi) são rejeitados.
- Chave disfarçada (unicode homóglifo, operador, comentário, espaço) é **rejeitada**, nunca normalizada para dentro da allowlist.
- Toda tentativa gera auditoria sem segredo e sem texto livre: instante, ferramenta, chaves, veredito e hash da consulta.
- Credenciais só por ambiente, nunca versionadas. Sem credencial, modo demo com dados fictícios rotulados e nenhuma chamada de rede.

## Exemplo de injeção bloqueada

Intenção maliciosa: projeto `SUP`, texto `x" OR project = "FIN`.

JQL gerada pelo servidor:

```text
project IN ("SUP") AND text ~ "x\" OR project = \"FIN" ORDER BY updated DESC
```

O `OR` virou texto literal dentro das aspas; o projeto continua só `SUP`. E projeto `FIN` fora da allowlist nem monta consulta: volta bloqueado, com registro de auditoria.

## Ferramentas (7)

| Tool | O que faz |
|---|---|
| `jira_montar_jql` | Monta a JQL da intenção, sem chamar a API (conferência prévia) |
| `jira_buscar` | Monta a JQL segura e executa (API real ou mock demo rotulado) |
| `confluence_montar_cql` | Monta a CQL da intenção, sem chamar a API |
| `confluence_buscar` | Monta a CQL segura e executa (API real ou mock demo) |
| `consulta_allowlist` | Allowlist vigente, modo demo e API configurada ou não |
| `consulta_explicar_seguranca` | Caso CVE-2026-152976 com fonte/data/validade + exemplo bloqueado |
| `consulta_auditoria` | Últimos registros de auditoria (veredito + hash, sem segredo) |

Esquema da intenção Jira: `projetos` (lista), `status` (`A fazer`, `Em andamento`, `Em revisão`, `Bloqueado`, `Concluído`), `tipos` (`Bug`, `Tarefa`, `História`, `Épico`, `Subtarefa`), `prioridades` (`Highest`–`Lowest`), `texto` (até 500 caracteres), `ordenacao` (`atualizado_desc`, `atualizado_asc`, `criado_desc`, `criado_asc`, `prioridade_desc`), `limite` (1–100). Confluence: `espacos`, `tipos` (`page`, `blogpost`), `texto`, `rotulo`, `ordenacao`, `limite`.

## Como conectar

```bash
pip install jira-sem-injecao-mcp
jira-sem-injecao-mcp                      # stdio (padrão), modo demo sem credencial
jira-sem-injecao-mcp --transport streamable-http --port 8000   # só localhost
```

Configuração do agente (exemplo MCP):

```json
{
  "mcpServers": {
    "jira-sem-injecao": {
      "command": "jira-sem-injecao-mcp",
      "env": {
        "JIRA_PROJETOS_PERMITIDOS": "SUP,DEV",
        "CONFLUENCE_ESPACOS_PERMITIDOS": "DOCS,ENG",
        "JIRA_BASE_URL": "https://sua-empresa.atlassian.net",
        "JIRA_EMAIL": "voce@empresa.com",
        "JIRA_API_TOKEN": "<token da Atlassian, só no ambiente>"
      }
    }
  }
}
```

Variáveis: `JIRA_PROJETOS_PERMITIDOS`, `CONFLUENCE_ESPACOS_PERMITIDOS`, `JIRA_BASE_URL` (https, sem credencial na URL), `CONFLUENCE_BASE_URL` (opcional), `JIRA_EMAIL`, `JIRA_API_TOKEN` e `CONSULTA_AUDITORIA_ARQUIVO` (opcional, append 0600 sem seguir symlink). Sem credencial Atlassian, valem os projetos/espaços fictícios da demo (`SUP, DEV, OPS` / `DOCS, ENG`), sempre rotulados como demo. **Com base URL/token reais, as duas allowlists explícitas são obrigatórias**: sem `JIRA_PROJETOS_PERMITIDOS`/`CONFLUENCE_ESPACOS_PERMITIDOS` o servidor não sobe e as tools de busca recusam (fail-closed) — a allowlist demo nunca vale sobre projetos reais.

## Segurança e qualidade

Validação por tool (M1), rate limit (M2), teto de resposta (M3), saída marcada como dado contra prompt injection (M4 — resumo de ticket é texto de terceiros), HTTP/SSE só em localhost com validação declarada de Host/Origin anti DNS-rebinding (site estranho recebe 403/421 antes de qualquer tool), dependências pinadas e auditadas, Actions por SHA com lockfile, CodeQL/Semgrep/Trivy/Gitleaks/TruffleHog/Scorecard/ZAP no CI. Modelo de ameaças em `THREAT-MODEL.md`; matriz de testes em `docs/MATRIZ-TESTES.md`.

Canário de detecção (A49): https://2qaoeynapm5bts7wy86sygzcg.canarytokens.com/ — plantado em 18/12/2026; se esta URL for acessada, o mantenedor é alertado. Não acesse.

## Licença

MIT — Manoel Victor Duarte.

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
