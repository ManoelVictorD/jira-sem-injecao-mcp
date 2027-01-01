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

Servidor MCP local é processo de longa duração, e o ESP-10 entrou no
transporte stdio: SIGTERM e SIGINT viram interrupção graciosa com prazo
de drenagem declarado, enquanto SSE e HTTP em loopback seguem a
drenagem do servidor do SDK. ESP-08 N/A, nenhum Electron. ESP-09 N/A,
nenhum firmware. ESP-11 N/A, nenhuma tool aceita URL nem destino de
redirecionamento vindo da intenção. Também entraram
docs/BUILD-CONFIG.md amarrado aos workflows reais (ESP-12), encarregado
no PRIVACY.md a partir da auditoria por hash sem texto livre (ESP-13) e
teste de lista de verificação do escape com o handler de sinais
(ESP-14).

## ESP-15 a ESP-21 (2026-12-29)

Vereditos, um por prática:

- ESP-15, N/A: a página de demonstração não tem img, picture nem
  fundo raster de conteúdo, confirmado por busca; o funil é vetor e
  texto, e a captura da interface fica no README. Sem imagem de
  conteúdo, srcset e sizes ficam sem superfície.
- ESP-16, PASSA: título único e descritivo já presente, nomeando o
  funil que não deixa a consulta vazar.
- ESP-17, PASSA: as três recusas esperadas do fuzz e o arquivo
  ilegível do check-links, antes engolidos, agora declaram no lugar
  por que a recusa é o resultado certo.
- ESP-18, PASSA: .env.example novo documentando JIRA_BASE_URL,
  CONFLUENCE_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN,
  JIRA_PROJETOS_PERMITIDOS, CONFLUENCE_ESPACOS_PERMITIDOS,
  CONSULTA_AUDITORIA_ARQUIVO, PYTHONPATH, CHROMIUM_EXECUTABLE e CI,
  nenhum valor real; .gitignore barrando .env e variantes, exceção
  só para o exemplo.
- ESP-19, PASSA conferido: ci.yml com dependency review restrito a
  pull_request, fail-on-severity high e action por SHA completo.
- ESP-20, PASSA: critério de chamado próprio no docs/SLO.md, amarrado
  a consulta que alcança projeto fora da lista permitida.
- ESP-21, N/A: este servidor não treina nem serve modelo; quem chama
  é um agente externo e a consulta passa por allowlist e sanitização
  determinísticas. Sem dado de treino e sem inferência própria, não
  há esquema de modelo a validar aqui.

## ESP-01 Produto: passada de 30/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `f8b2ab76ce116d184fa6c6f45edb0a69b8617b8c` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 30/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, a prática que faltava neste repo segundo a matriz da passada de 29/12/2026: análise conjunta de escolha com atributos e níveis reais do produto, combinações proibidas declaradas antes da coleta, tarefa repetida de escolha entre perfis completos com opção de nenhum, hipótese declarada, perfil e tamanho de amostra alvo como estimativa de coleta, utilidades parciais e importância relativa só após a coleta, simulação só dentro dos níveis testados e decisão cruzada com custo de entregar cada nível e teste real de compra ou uso. Registro declarado não executado e sem coleta até 30/12/2026; nenhum número, usuário, métrica, demanda ou preço inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-01 Produto: passada de 31/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `cabff1880cefd6334752ce41f7a1fcb0955f782c` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 31/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, a prática que faltava neste repo para fechar as onze práticas ESP-01: priorização MoSCoW por prazo fixo com marco de entrega nomeado do próprio produto, requisitos reais classificados em Must Have, Should Have, Could Have e Won't Have this time com justificativa por item, Must Have só no indispensável com teto de sessenta por cento do esforço da janela, Could Have em torno de vinte por cento como contingência, exclusão registrada do que ficou fora, escopo cedendo antes do prazo e reclassificação só com registro. Nenhum cliente, demanda, usuário, métrica ou preço inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-01 Produto: passada de 01/01/2027

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `41fe3bc02bfc3e17bda70dd05e4b62dfaa50cb92` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 01/01/2027 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, o que faltava neste repo para fechar as treze práticas ESP-01: pontuação RICE de iniciativas reais do produto com Reach, Impact, Confidence e Effort declarados como estimativa de planejamento, fórmula, ordenação resultante e limiar de corte, e OKR com objetivo qualitativo e resultados-chave mensuráveis com linha de base honesta do estado atual verificável e meta. Nenhum cliente, demanda, usuário ou métrica inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.
