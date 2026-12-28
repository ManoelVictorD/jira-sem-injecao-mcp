# Privacidade — jira-sem-injecao-mcp — Consulta Jira/Confluence que não vaza por injeção

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## Encarregado pelo tratamento (artigo 41 da LGPD, A187 em 28/12/2026)

Fluxo real deste projeto: intenção de busca, chaves dentro da allowlist e conteúdo devolvido pela instância configurada, com auditoria por veredito e hash sem texto livre. O papel de encarregado pelo
tratamento, para comunicação com titulares e com a ANPD sobre este
projeto, é exercido pelo mantenedor do repositório pelo canal já
existente: o e-mail victorduarterabelo@gmail.com já divulgado no SECURITY.md, sem colar ticket nem página de terceiros. Nenhuma pessoa nova nem canal novo foi
inventado para este registro. Pedido de titular deve trazer só o
necessário para localizar o dado no aparelho ou no conjunto público,
sem anexar documento nem dado de terceiro.
