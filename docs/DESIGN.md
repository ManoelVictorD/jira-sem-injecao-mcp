# Design — jira-sem-injecao-mcp

## Identidade: funil de consulta

O produto é um funil: intenção larga entra, consulta estreita e segura sai. A identidade traduz isso sem enfeite genérico: **azul índigo profundo** (o corpo do funil, confiança) + **ciano gelo** (o que passa limpo), funil/escudo geométrico como elemento (logo SVG, card do hero com recorte diagonal, gargalos numerados que estreitam com margens crescentes). Nunca paleta Armadaine; nunca repetir a ficha marrom-café do projeto MCP irmão.

## Tokens (versionados em `docs/styles.css`)

| Token | Valor | Uso |
|---|---|---|
| `--indigo-950` | `#17173d` | fundo da consulta, títulos |
| `--indigo-800` | `#26245e` | card do funil, destaques |
| `--indigo-600` | `#3b38a8` | gradiente do topo |
| `--ciano-gelo` | `#bfeef5` | texto sobre índigo, logo |
| `--ciano-500` | `#0c6e86` | rótulos e foco (AA sobre branco 5,85:1 e sobre `--fundo` 5,28:1; corrigido 18/12 — `#0e7c96` dava 4,36:1 sobre o fundo, axe serious em navegador real) |
| `--ciano-400` | `#38c8dd` | acento, botão primário |
| `--fundo` | `#eef4fb` | fundo da página |
| `--texto` / `--texto-suave` | `#1c1e3a` / `#454a6e` | texto principal/secundário (AA) |
| `--ok-*` / `--bloqueio-*` | verde/vermelho suaves | veredito permitido/bloqueado |

Tipografia do sistema (zero fonte externa, performance e privacidade), mono para consulta/auditoria. Hierarquia: hero com pergunta-dor, números do caso, funil em três gargalos, teste interativo, como conectar. Respiro generoso, cards com sombra suave, foco visível de 3px, `prefers-reduced-motion` respeitado.

## Estados e dados extremos

- Aguardando intenção (veredito neutro), permitido (verde), bloqueado (vermelho), vazio (nenhum ticket demo, com leitura do porquê), erro de base indisponível no rodapé sem quebrar a página.
- Texto longo/extremo: consulta quebra linha (`overflow-wrap`), auditoria e tickets idem; overflow horizontal conferido nos 3 viewports pelo console-check.
- Ataques prontos são parte da experiência: o usuário vê o bloqueio/escape acontecer, não só lê sobre ele.

## QA visual

Screenshots desktop 1440×900, tablet 768×1024 e mobile 390×844 olhados no nascimento, baselines versionadas em `tests/visual-baselines/`, gate conjunto regressão visual + axe (0 critical/serious) + console zero no CI.
