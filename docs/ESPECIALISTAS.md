# Especialistas por disciplina — jira-sem-injecao-mcp (A110/F93)

Camada adicional aos 9 auditores AUD-01–09 e à auditoria
mecânica/quíntupla: nenhum substitui o outro, ambos crescem, nada
diminui. Nascimento em 18/12/2026; evidência local: 72 testes verdes,
coverage 88,16%, mutação 5/5, axe/console/visual/perf verdes.
Departamento sem superfície é N/A justificado, nunca pulado.

| ID | Departamento | Veredito | Referência → decisão → evidência |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | dor CVE-2026-152976 → intenção estruturada, nunca consulta pronta |
| ESP-02 | Arquitetura de software | PASSA | MCP stdio/SSE/streamable-http loopback fail-closed, módulos por fronteira |
| ESP-03 | UX/UI/design system | PASSA | funil índigo/ciano gelo, tokens versionados, ataques prontos na demo |
| ESP-04 | Front-end | PASSA | demo `textContent`-only, CSP fechada, console zero |
| ESP-05 | Back-end/API | PASSA | allowlist antes de montar, escape por contexto, rate limit, tetos |
| ESP-06 | Dados/BI | PASSA | base do caso com fonte/data/validade, sincronia demo/pacote no CI |
| ESP-07 | Mobile | N/A | sem app mobile/loja; responsivo web em ESP-03/16 |
| ESP-08 | Desktop | N/A | sem app desktop empacotado |
| ESP-09 | IoT/embarcado | N/A | sem firmware/hardware |
| ESP-10 | Cloud/DevOps/SRE | PASSA | Pages + CI completo, custo zero, uptime/ZAP/Scorecard |
| ESP-11 | Segurança ofensiva | PASSA | injeção OR/aspas/comentário/curinga/unicode atacados em teste + fuzz |
| ESP-12 | Segurança defensiva/AppSec | PASSA | loopback, pip-audit/Trivy/SBOM, canário A49 plantado |
| ESP-13 | Privacidade/LGPD/governança IA | PASSA | auditoria sem segredo/texto livre; saída marcada como dado |
| ESP-14 | QA/testes todas camadas | PASSA | matriz completa, E2E MCP, propriedade, mutação break 100% |
| ESP-15 | Performance | PASSA | budget de bytes medido + limite de itens/resposta |
| ESP-16 | Acessibilidade | PASSA | axe 0 violações + gate visual 3 viewports |
| ESP-17 | Código limpo/higiene | PASSA | ruff + mypy + bandit executados no CI |
| ESP-18 | Documentação/DX | PASSA | README com esquema/exemplo, arquitetura, design, matriz, auditoria |
| ESP-19 | Release/supply chain | PASSA | deps pinadas, package-data, SBOM, Actions por SHA + lock |
| ESP-20 | Observabilidade/incidente | PASSA | auditoria por consulta com hash; INCIDENT-RESPONSE próprio |
| ESP-21 | Dados/ML/IA | PASSA | superfície de agentes: anti-injection na entrada e na saída; sem modelo próprio |

Canário A49: presente em README.md e THREAT-MODEL.md, conferido por
leitura de arquivo; URL nunca acessada.

## ESP-01 aplicado e verificado em 2026-12-25 (passada das 06:15, grupo E)

ESP-01 produto aplicado e verificado neste commit, filho direto do HEAD
base `038682d931187a9278fc4f9d52be34f21719d37f` relido no remoto antes da edição. As sete práticas do
catálogo ESP-01, incluindo as inserções de 19 a 25/12, estão em
`docs/PRODUTO.md` com conteúdo específico deste produto: feature toggles
com ciclo de vida, árvore de oportunidade e solução com North Star
registrada sem telemetria afirmada, Kano hipotético sem amostra com as
classes obrigatória, desempenho, atrativa, indiferente e reversa, CD3
ordenado, pré-mortem com dono, mapeamento de suposições com teste do
quadrante importante sem evidência e mapa de impacto com ator, impacto,
entregável e suposição testável. Nenhum número, usuário, métrica ou
amostra inventado: hipótese registrada como hipótese. Vereditos
existentes das demais disciplinas preservados sem alteração nesta passada.

## ESP-01 Produto: passada de 28/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `b11b9fe32ffa0738b32c2332dd2e13ce51da8402` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 28/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, as duas práticas que completam as nove do catálogo ESP-01 neste repo: teste de porta falsa com candidata específica do produto, ponto de entrada honesto, hipótese e limiar de decisão definidos antes da exposição, registro do resultado declarado como não executado até a janela rodar e retirada do artefato ao fim da janela; e sensibilidade de preço de Van Westendorp com conceito precificado e unidade de cobrança declarados antes da coleta, quatro perguntas abertas, respostas fora da ordem crescente contadas e tratadas por critério declarado, curvas acumuladas e faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal, com ponto de indiferença e ponto ótimo só como referência de percepção e decisão final cruzada com custo, margem e teste real de compra. Nenhum número, usuário, métrica, amostra ou preço inventado como fato; hipótese e estimativa registradas como tais. Vereditos existentes das demais disciplinas preservados sem alteração.

## A187 em 28/12/2026: ESP-08 a ESP-14

Passada diária sobre o servidor MCP local de consulta Jira e Confluence por intenção estruturada, base lida antes da aplicação e
HEAD remoto conferido antes do push. ESP-08 N/A nomeado: nenhum Electron
real neste repo, dependência nem empacotamento de desktop, molde em
documentação não é superfície. ESP-09 N/A nomeado: nenhum firmware nem
dispositivo neste repo, nenhuma interface de rede ou depuração de
dispositivo para desativar. ESP-10 PASSA: SIGTERM e SIGINT no transporte stdio convertidos em interrupção graciosa com prazo declarado, provados no teste de lista de verificação; SSE e HTTP em loopback seguem a drenagem do servidor do SDK. ESP-11 N/A nomeado: busca no código
não achou redirecionamento controlado por parâmetro ou entrada; o único
destino de navegação programática, quando existe, é a própria página no
frame-buster, sem destino externo vindo de entrada. ESP-12 PASSA:
docs/BUILD-CONFIG.md novo, amarrado aos 15 workflows reais e
às ferramentas neles presentes, com achados triados. ESP-13 PASSA:
encarregado pelo tratamento indicado no PRIVACY.md a partir do fluxo
real, pelo canal já existente no projeto. ESP-14 PASSA: teste novo
baseado em lista de verificação sobre escape do texto livre e encerramento do transporte stdio, com lista e cobertura
declaradas no próprio teste e rodando na suíte do repo.
