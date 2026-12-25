# Produto — jira-sem-injecao-mcp — Consulta Jira/Confluence que não vaza por injeção



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: feature toggles com ciclo de vida (2026-12-25)

Nenhum toggle de experimento ativo hoje, sem hipótese de experimento ligada e sem métrica de guarda coletada. Todo toggle novo nasce registrado com tipo (release, experimento, operação com kill switch ou permissão), dono, prazo de remoção e teste nos dois estados antes de ligar. Experimento só liga com hipótese e métrica de guarda escritas antes. Fonte: Hodgson e Fowler, Feature Toggles, martinfowler.com.

Toggle nomeado existente no desenho: modo demo sem credencial, tipo permissão, dono mantenedor, remoção quando houver credencial por ambiente configurada, teste nos dois estados (demo sem rede e uso real com allowlist). Kill switch de operação: esvaziar a allowlist bloqueia toda consulta na mesma passada.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): consultas Jira e Confluence montadas pelo servidor a partir de intenção estruturada, sem leitura fora da allowlist, definição registrada sem telemetria coletada hoje e medição apenas local quando houver.

Oportunidades a partir da dor real:
- injeção de JQL e CQL contorna allowlist de projetos e espaços e o agente lê fora do permitido
- allowlist conferida depois de montar a consulta lê a consulta já adulterada
- texto livre do agente vira sintaxe quando entra sem escape por contexto
- auditoria de tentativa vaza segredo ou texto livre se registrar a consulta crua

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| servidor MCP local que monta JQL e CQL ele mesmo, com escape por contexto e allowlist imposta em código antes da API | adotada | texto livre nunca vira sintaxe e projeto fora da lista nem monta consulta |
| aceitar JQL pronta do agente e filtrar depois | descartada | é o desenho que a CVE mostrou contornável |
| bloquear palavras como OR numa lista de proibidas | descartada | injeção muda a forma e a lista sempre fica para trás |
| normalizar chave disfarçada para dentro da allowlist | descartada | homóglifo e operador devem ser rejeitados, nunca corrigidos para dentro |

Hipótese: não existir campo de consulta pronta elimina a classe inteira de injeção, em vez de filtrar caso a caso. Teste de suposição: intenção com texto malicioso gera JQL com o texto literal entre aspas e projeto fora da allowlist volta bloqueado; limiar hipotético de nenhum desvio nos casos adversariais da suíte. Sem amostra de uso coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado, sem par funcional e disfuncional coletado e sem coeficiente inventado. Regra de decisão: funcionalidade da classe obrigatória incompleta reprova o lançamento; item das classes indiferente e reversa só permanece ou é recusado com a justificativa registrada na tabela. Fonte: Kano, Seraku, Takahashi e Tsuji, Attractive Quality and Must-Be Quality, 1984.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| allowlist conferida sobre a intenção, em código, antes de montar ou chamar a API | obrigatória | é a invariante que a CVE mostrou necessária |
| campo de JQL ou CQL pronta inexistente na intenção | obrigatória | sem campo, não há consulta pronta para injetar |
| escape por contexto de aspas, barra, curingas e quebras | desempenho | quanto mais contexto escapado, menos desvio possível |
| rejeição de caractere de controle e formatação invisível | desempenho | fecha disfarce por zero width e bidi |
| auditoria sem segredo e sem texto livre, com hash da consulta | atrativa | prova a tentativa sem vazar o conteúdo |
| modo demo com dados fictícios rotulados e sem rede | atrativa | testa sem credencial e sem tocar no Jira real |
| ordenação e limite na intenção estruturada | indiferente | conveniência de consulta; mantida dentro do esquema fechado |
| prioridade e tipo como enum fechado | indiferente | organiza a busca sem abrir sintaxe; justificado |
| aceitar consulta pronta de agente confiável | reversa | reabriria a superfície da CVE; recusado |
| normalizar chave disfarçada para dentro da allowlist | reversa | transformaria ataque em acesso; recusado |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão, com recálculo quando escopo ou prazo mudar. Fonte: Donald G. Reinertsen, The Principles of Product Development Flow, 2009.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| novos casos adversariais de injeção na suíte a cada técnica nova | 10 | 1 | 10,00 |
| aviso de validade da base do caso CVE versionada | 8 | 1 | 8,00 |
| exemplos de intenção segura por ferramenta | 5 | 1 | 5,00 |
| cobertura de mais campos estruturados sem abrir sintaxe | 7 | 2 | 3,50 |
| relatório de auditoria agregado sem texto livre | 6 | 2 | 3,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, escritas antes da discussão, agrupadas e convertidas em mitigação, sinal de alerta precoce ou decisão registrada com dono. Fonte: Gary Klein, Performing a Project Premortem, Harvard Business Review, setembro de 2007.

- Causa: agente lê projeto fora da allowlist por técnica de injeção nova. Resposta: mitigação: intenção fechada e escape por contexto com fuzz na suíte; dono: mantenedor.
- Causa: credencial vaza em log de auditoria. Resposta: mitigação: auditoria sem segredo e sem texto livre, só hash; dono: mantenedor.
- Causa: modo demo é confundido com dado real do Jira. Resposta: mitigação: dados fictícios rotulados e nenhuma chamada de rede sem credencial; dono: mantenedor.
- Causa: enum novo do Jira é rejeitado e o usuário desliga a proteção. Resposta: sinal precoce: erro claro nomeando o valor fora da lista; decisão: atualizar o enum em código; dono: mantenedor.
- Causa: saída do ticket injeta instrução no agente que lê. Resposta: mitigação: saída marcada como dado, não como instrução; dono: mantenedor.

## ESP-01 Produto: mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e por evidência observável. Opinião sem observação conta como ausência de evidência. O quadrante importante e sem evidência é testado primeiro, e a decisão de perseverar, pivotar ou encerrar fica registrada com o resultado do teste quando ele rodar. Fonte: David J. Bland e Alexander Osterwalder, Testing Business Ideas, Strategyzer.

| Suposição | Tipo | Importância | Evidência observável | Teste | Decisão registrada |
|---|---|---|---|---|---|
| time quer agente consultando Jira sem risco de leitura fora do permitido | desejabilidade | alta | sem evidência observável | teste do quadrante importante sem evidência: intenção maliciosa bloqueada e auditada | perseverar se nenhum caso adversarial desviar; corrigir na mesma passada se desviar |
| intenção estruturada cobre as consultas reais do time | factibilidade | alta | parcial, campos fechados de projeto, status, tipo, prioridade, texto, ordenação e limite | levantar consultas recusadas pelo esquema | perseverar ampliando enum em código, nunca abrindo sintaxe |
| servidor local gratuito sustenta manutenção sem receita | viabilidade | média | sem evidência observável | medir esforço de acompanhar mudanças da API do Jira | perseverar enquanto a invariante couber em código local |
| auditoria com hash basta para investigar tentativa | desejabilidade | média | sem evidência observável | teste de reconstrução do veredito a partir do registro | pivotar o registro se faltar contexto sem vazar texto |

## ESP-01 Produto: mapa de impacto

Objetivo mensurável: nenhuma consulta montada fora da allowlist e nenhum texto livre virando sintaxe, conferido na suíte adversarial e na auditoria sem segredo. Sem entrega órfã de objetivo, ator e impacto. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento. Fonte: Gojko Adzic, Impact Mapping, gojko.net.

| Ator | Impacto (mudança de comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| agente de IA Aplicada | consulta só dentro da allowlist, mesmo sob texto malicioso | intenção estruturada montada pelo servidor | suposição testável: injeção vira texto literal entre aspas |
| responsável pelo Jira | mantém projeto e espaço fora do alcance do agente | allowlist imposta em código antes da API | suposição testável: projeto fora da lista nem monta consulta |
| mantenedor | investiga tentativa sem ler segredo nem texto livre | auditoria com veredito e hash | suposição testável: o registro não contém credencial |
| time que adota | testa sem credencial antes de ligar no Jira real | modo demo rotulado e sem rede | suposição testável: demo não chama a API |
