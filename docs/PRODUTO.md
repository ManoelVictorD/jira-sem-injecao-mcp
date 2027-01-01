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

## ESP-01 Produto: teste de porta falsa e sensibilidade de preço de Van Westendorp (passada de 28/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem exposição feita, sem amostra coletada e sem demanda, clique ou preço afirmado como fato. As duas práticas desta passada completam as nove do catálogo ESP-01 neste repo.

### Teste de porta falsa

Candidata ainda sem demanda provada: modo de auditoria que lista as consultas JQL e CQL montadas a partir da intenção, com a allowlist conferida antes da chamada. Ponto de entrada real na página da demonstração, junto ao exemplo de intenção estruturada que vira consulta montada pelo servidor, sugerindo disponibilidade sem cobrar por algo inexistente. Fonte: Testing Business Ideas, seção 2.5 Fake Door.

- Hipótese declarada antes da exposição: quem avalia o servidor depois da CVE-2026-152976 quer ver a trilha da montagem antes de ligar o agente ao Jira e ao Confluence reais.
- Limiar de decisão definido antes da exposição: construir só se, na janela registrada, os pedidos de aviso forem a maioria dos cliques e houver pedido de pelo menos 2 perfis distintos, como segurança e plataforma; expostos, cliques e pedidos anotados antes de decidir.
- Clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrança e sem coleta além do pedido.
- Registro do resultado: hipótese, limiar, expostos, cliques e pedidos anotados nesta seção ao fim da janela; sem exposição feita até 28/12/2026, nenhum número é afirmado e a decisão fica pendente da janela.
- Retirada do artefato: a porta sai do ar ao fim da janela do teste, construída ou não a candidata, sem manter promessa no lugar onde a necessidade aparece.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado declarado antes da coleta: suporte e atualização do servidor MCP com escape por contexto e allowlist imposta em código, incluindo revisão quando o Jira ou o Confluence mudar a sintaxe. Unidade de cobrança declarada: reais por mês, por instância do servidor. Perfil e tamanho da amostra: time de plataforma ou segurança que expõe Jira e Confluence para agente de IA Aplicada; amostra alvo declarada como estimativa de coleta: 20 respondentes desse perfil, sem amostra coletada até 28/12/2026. Fonte: CRAN, pacote pricesensitivitymeter, Van Westendorp Price Sensitivity Meter Analysis.

Quatro perguntas abertas, nesta ordem, sem valor sugerido na pergunta:
1. Barato demais a ponto de duvidar da qualidade: abaixo de que valor mensal por instância você duvidaria que a allowlist é mesmo conferida sobre a intenção, antes da montagem?
2. Barato: a partir de que valor o suporte pareceria barato diante de um ticket fora da allowlist lido pelo agente?
3. Caro: a partir de que valor ele começaria a parecer caro, mas ainda cogitável para manter a consulta montada pelo servidor?
4. Caro demais para considerar: acima de que valor você nem cogitaria pagar e voltaria a deixar o agente entregar a consulta pronta?

- Respostas fora da ordem crescente entre as quatro perguntas são contadas como inválidas, registradas com a contagem e excluídas das curvas por critério declarado antes da coleta, sem correção silenciosa do valor respondido.
- Leitura: curvas acumuladas das quatro respostas sobre a mesma escala de preço; faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; ponto de indiferença e ponto ótimo lidos só como referência de percepção, nunca como demanda provada.
- Decisão final cruzada com custo de manter o conceito, margem necessária e teste real de compra antes de qualquer preço virar oferta; percepção de preço sozinha não autoriza cobrar.
- Registro do resultado: conceito, unidade, perfil, tamanho da amostra, respostas inválidas, curvas, os quatro pontos e a decisão tomada anotados nesta seção quando a coleta rodar; sem coleta feita até 28/12/2026, nenhuma faixa é afirmada.

## ESP-01 Produto: análise conjunta de escolha (passada de 30/12/2026)

Decisão que a análise precisa sustentar: montar a oferta do servidor MCP que consulta Jira e Confluence sem vazar por injeção, para equipe que liga agente às próprias credenciais. Registro sem número inventado: atributo e nível abaixo são do produto real já descrito neste documento, hipótese aparece como hipótese e nenhum respondente, escolha, demanda ou preço é afirmado como fato. Fonte: Stanford Graduate School of Business, Conjoint Analysis in Marketing Research: A Review of New Developments, Working Paper 1070.

Atributos poucos e independentes, com níveis realistas e concretos:
- montagem da consulta: intenção estruturada virando JQL e CQL no servidor; o mesmo mais escape por contexto demonstrado; os dois mais modo de auditoria listando cada consulta montada.
- trava de alcance: allowlist de projetos e espaços em código; allowlist mais recusa registrada antes da chamada à API; os dois mais relatório da recusa para revisão da equipe.
- instalação: servidor local gratuito; local com configuração guiada da allowlist; hospedado com a mesma trava e sem guardar credencial do cliente.
- preço: três níveis em reais por mês por equipe, fixados antes da coleta a partir da faixa de percepção quando ela existir, sem valor afirmado nesta seção.

Combinações impossíveis ou proibidas declaradas antes da coleta: perfil com campo para o agente entregar consulta pronta é proibido em qualquer nível, assim como hospedado que retenha credencial ou conteúdo do Jira do cliente. Perfil combinado fora dessas proibições é montado só com os níveis acima, sem nível novo criado na hora da tarefa.

Tarefa de escolha repetida: em cada tarefa, escolher entre três perfis completos do servidor ou nenhum deles, imaginando ligar o agente da equipe ao Jira e ao Confluence reais. A opção de nenhum fica sempre visível, porque recusar todos os perfis é resposta real e não erro de coleta. A ordem dos perfis e das tarefas varia entre respondentes para a posição não virar atributo escondido.

- Hipótese declarada antes da coleta: a equipe troca conveniência de instalação por prova de que a allowlist barra antes da chamada e pela trilha de auditoria da montagem.
- Perfil e tamanho da amostra: desenvolvedor e time de plataforma que liga agente a Jira e Confluence com as próprias credenciais; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem coleta até 30/12/2026.
- Leitura só após a coleta: utilidades parciais estimadas por nível e importância relativa de cada atributo lida pela amplitude entre seus níveis, com a contagem de escolhas de nenhum relatada junto, sem transformar preferência declarada em demanda provada.
- Simulação de preferência só dentro dos níveis testados, nunca extrapolada para nível, preço ou combinação fora da tarefa, e nunca lida como receita ou venda provada.
- Decisão final cruzada com o custo de entregar cada nível escolhido e com teste real de compra ou uso antes de qualquer perfil virar oferta, plano ou preço público.
- Registro do resultado: NÃO executado e sem coleta até 30/12/2026. Quando rodar, atributos, níveis, proibições, tarefas, perfil, tamanho da amostra, utilidades parciais, importâncias relativas, simulações dentro dos níveis testados e decisão tomada serão anotados nesta seção; até lá nenhuma utilidade, importância ou preferência é afirmada.

## ESP-01 Produto: priorização MoSCoW por prazo fixo (passada de 31/12/2026)

Prazo que manda nesta classificação: a janela fechada é a entrega declarada da próxima versão do servidor MCP, com data travada para a equipe que liga agente ao Jira e ao Confluence poder adotar a trava antes de ampliar o uso do agente nas próprias credenciais. A data é o marco declarado do produto, não promessa a cliente nomeado, e nenhum requisito abaixo inventa usuário, demanda, métrica ou preço. Fonte: Agile Business Consortium, What is MoSCoW Prioritization.

Must Have, só o que sem ele a entrega perde o sentido ou fica ilegal, insegura ou inviável, somando no máximo sessenta por cento do esforço da janela:
- intenção estruturada virando JQL e CQL montadas no servidor, sem campo para o agente entregar consulta pronta, porque se o agente monta a consulta, a injeção volta e o servidor perde a razão de existir.
- allowlist de projetos e espaços em código, com recusa antes da chamada à API, porque sem trava de alcance, credencial ampla vira vazamento esperando instrução maliciosa.
- escape por contexto em cada valor interpolado, coberto por teste, porque um único valor sem escape reabre o buraco que a montagem estruturada fechou.

Should Have, importante e esperado, mas a entrega ainda se sustenta sem ele se a janela apertar:
- modo de auditoria listando cada consulta montada e cada recusa, porque dá prova para a equipe revisar, sem bloquear a consulta segura.
- configuração guiada da allowlist na instalação local, porque reduz erro de quem instala, embora o arquivo de configuração já funcione.

Could Have, desejável e primeiro a sair, reservado em torno de vinte por cento do esforço como contingência da janela:
- relatório de recusas para revisão periódica da equipe, porque ajuda a enxergar tentativa repetida, entra com a sobra.
- exemplos de intenção para os casos mais pedidos de Jira e Confluence, porque acelera adoção, não altera a trava.

Won't Have this time, fora desta entrega com exclusão registrada para não voltar de forma informal:
- hospedagem que retenha credencial ou conteúdo do Jira do cliente: exclusão registrada: guardar credencial alheia criaria o risco que o produto promete evitar.
- escrita em issue ou página nesta versão: exclusão registrada: leitura travada primeiro; escrita pede outra análise de alcance.

Se a data travar, relatório e exemplos cedem; montagem no servidor, allowlist e escape não cedem, porque sem eles não há entrega segura. Mudar item de categoria exige registro nesta seção, nunca combinação informal fora dela.

## ESP-01 Produto: pontuação RICE e OKR (passada de 01/01/2027)

Pontuação RICE das iniciativas reais deste produto, na fórmula Reach vezes Impact vezes Confidence dividido por Effort. Reach é alcance estimado por trimestre, Impact segue a escala de 0,25 a 3, Confidence é percentual de confiança na estimativa e Effort é semanas-pessoa. Todos os números são estimativa de planejamento declarada para ordenar o trabalho, nunca métrica de usuário coletada, porque nenhuma telemetria de uso existe hoje neste produto. Fonte do método: Intercom, RICE scoring model.

| Iniciativa | Reach | Impact | Confidence | Effort | RICE | Leitura |
|---|---|---|---|---|---|---|
| modo de auditoria listando cada consulta montada e cada recusa | 500 | 3 | 90% | 2 | 675 | equipe que liga agente ao Jira precisa provar o que foi lido e o que foi barrado |
| exemplos de intenção para os casos mais pedidos de Jira e Confluence | 600 | 1 | 90% | 1 | 540 | exemplo bom acelera adoção sem afrouxar a trava |
| configuração guiada da allowlist na instalação local | 450 | 2 | 80% | 2 | 360 | erro de allowlist na instalação é a porta mais provável de exposição |
| relatório de recusas para revisão periódica da equipe | 300 | 1 | 90% | 1 | 270 | tentativa repetida de injeção só aparece quando alguém soma as recusas |
| suporte a campos personalizados na intenção estruturada | 350 | 2 | 50% | 4 | 87,5 | campo personalizado é onde a montagem estruturada mais pode escorregar |

Ordenação resultante: 1º modo de auditoria listando cada consulta montada e cada recusa (675); 2º exemplos de intenção para os casos mais pedidos de Jira e Confluence (540); 3º configuração guiada da allowlist na instalação local (360); 4º relatório de recusas para revisão periódica da equipe (270); 5º suporte a campos personalizados na intenção estruturada (87,5). Limiar de corte deste ciclo: RICE de pelo menos 315; acima dele a iniciativa entra na fila do ciclo, abaixo espera a próxima rodada de pontuação, sem entrar por entusiasmo informal. Recalcular qualquer número pede registro nesta seção com motivo, para a ordenação não mudar em silêncio.

OKR do ciclo. Objetivo: Agente ligado ao Jira e ao Confluence sem conseguir ler fora da allowlist, com prova de cada consulta e de cada recusa.
Resultados-chave: (1) linha de base hoje, montagem estruturada, allowlist e escape entregues, sem modo de auditoria; meta, auditoria listando consulta montada e recusa sem vazar segredo nem texto livre, coberta por teste. (2) linha de base hoje, nenhuma escrita em issue ou página, por exclusão registrada; meta, manter zero rotas de escrita e zero retenção de credencial do cliente em toda entrega do ciclo. (3) linha de base hoje, zero iniciativas acima do corte RICE entregues; meta, as duas primeiras da ordenação entregues com CI verde e suíte de injeção ampliada a cada padrão novo conhecido.
Resultado-chave de segurança se mede em recusa provada e superfície que continua fechada, não em número de equipes adotantes sem coleta.
