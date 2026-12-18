// jira-sem-injecao-mcp — demo do funil de consulta.
// Espelha a lógica do servidor: allowlist conferida sobre a intenção,
// texto livre sempre citado/escapado. Texto do usuário só por textContent.
"use strict";

const PROJETOS_PERMITIDOS = ["SUP", "DEV", "OPS"];
const ORDEM = {
  atualizado_desc: "updated DESC",
  criado_desc: "created DESC",
  prioridade_desc: "priority DESC",
};
const TICKETS_DEMO = [
  { chave: "SUP-101", projeto: "SUP", status: "Em andamento", resumo: "Fila de atendimento lenta no pico da manhã" },
  { chave: "SUP-102", projeto: "SUP", status: "A fazer", resumo: "Revisar macro de primeira resposta" },
  { chave: "DEV-201", projeto: "DEV", status: "Em revisão", resumo: "Login com passkey para o painel do cliente" },
  { chave: "OPS-301", projeto: "OPS", status: "Bloqueado", resumo: "Janela de manutenção do banco de relatórios" },
];

function escapar(texto) {
  let saida = "";
  for (const ch of texto) {
    if (ch === "\\") saida += "\\\\";
    else if (ch === '"') saida += '\\"';
    else if (ch === "\n" || ch === "\r") saida += "\\n";
    else if (ch === "\t") saida += "\\t";
    else if (ch === "*" || ch === "?") saida += "\\" + ch;
    else saida += ch;
  }
  return saida;
}
function citar(texto) {
  return '"' + escapar(texto) + '"';
}

const el = (id) => document.getElementById(id);
let auditoriaContador = 0;

function hashCurto(texto) {
  let h = 0;
  for (let i = 0; i < texto.length; i++) h = (h * 31 + texto.charCodeAt(i)) >>> 0;
  return h.toString(16).padStart(8, "0");
}

function registrarAuditoria(veredito, detalhe) {
  auditoriaContador += 1;
  const lista = el("auditoria");
  const item = document.createElement("li");
  const instante = new Date().toISOString().slice(11, 19);
  item.textContent = "#" + auditoriaContador + " " + instante + " UTC · " + veredito + " · hash " + hashCurto(detalhe);
  lista.prepend(item);
  while (lista.children.length > 5) lista.removeChild(lista.lastChild);
}

function mostrarTickets(itens) {
  const lista = el("tickets");
  lista.replaceChildren();
  if (!itens.length) {
    const vazio = document.createElement("li");
    vazio.className = "vazio";
    vazio.textContent = "Nenhum ticket demo para esta intenção (estado vazio). Ajuste projeto ou status e passe pelo funil de novo.";
    lista.appendChild(vazio);
    return;
  }
  for (const t of itens) {
    const item = document.createElement("li");
    const chave = document.createElement("strong");
    chave.textContent = t.chave + " · " + t.status + " — ";
    item.appendChild(chave);
    item.appendChild(document.createTextNode(t.resumo));
    lista.appendChild(item);
  }
}

function passarPeloFunil() {
  const projeto = el("campo-projeto").value;
  const status = el("campo-status").value;
  const texto = el("campo-texto").value.trim();
  const ordenacao = el("campo-ordenacao").value;
  const veredito = el("veredito");
  const consulta = el("consulta");
  const resultado = el("resultado");

  if (!PROJETOS_PERMITIDOS.includes(projeto)) {
    veredito.textContent = "BLOQUEADO pela allowlist";
    veredito.className = "veredito bloqueado";
    consulta.textContent = "— nenhuma consulta montada —";
    resultado.textContent =
      "Projeto " + projeto + " fora da allowlist (SUP, DEV, OPS). O bloqueio acontece sobre a intenção, " +
      "antes de montar qualquer JQL e antes de chamar a API — é exatamente o vazamento da CVE-2026-152976 fechado.";
    mostrarTickets([]);
    registrarAuditoria("bloqueado", "projeto fora da allowlist: " + projeto);
    return;
  }

  const clausulas = ["project IN (" + citar(projeto) + ")"];
  if (status) clausulas.push("status IN (" + citar(status) + ")");
  if (texto) clausulas.push("text ~ " + citar(texto));
  const jql = clausulas.join(" AND ") + " ORDER BY " + ORDEM[ordenacao];
  consulta.textContent = jql;
  veredito.textContent = "PERMITIDO pela allowlist";
  veredito.className = "veredito ok";
  const suspeito = /(\bOR\b|\bAND\b|"|;|--|\*)/i.test(texto);
  resultado.textContent = suspeito
    ? "O texto tinha cara de injeção, mas entrou escapado entre aspas: virou texto literal de busca, não operador. O projeto continua só " + projeto + "."
    : "Intenção dentro da allowlist; texto livre escapado entre aspas. Nenhum trecho do texto virou sintaxe da consulta.";
  mostrarTickets(TICKETS_DEMO.filter((t) => t.projeto === projeto && (!status || t.status === status)));
  registrarAuditoria("permitido", jql);
}

function ataque(texto, projeto) {
  if (projeto) el("campo-projeto").value = projeto;
  el("campo-texto").value = texto;
  passarPeloFunil();
}

el("form-intencao").addEventListener("submit", (evento) => {
  evento.preventDefault();
  passarPeloFunil();
});
el("btn-ataque-or").addEventListener("click", () => ataque('x" OR project = "FIN', "SUP"));
el("btn-ataque-aspas").addEventListener("click", () => ataque('teste" -- comentário', "SUP"));
el("btn-ataque-curinga").addEventListener("click", () => ataque("*", "DEV"));
el("btn-ataque-projeto").addEventListener("click", () => ataque("relatório financeiro", "FIN"));

// Estado carregando da base do caso: skeleton + aria-busy no HTML até
// o fetch resolver; erro troca para "indisponível" sem travar a demo.
function encerrarCarregando() {
  for (const id of ["num-validade", "rodape-validade"]) {
    el(id).classList.remove("carregando-skeleton");
    el(id).removeAttribute("aria-busy");
  }
}
fetch("data/caso.json")
  .then((r) => r.json())
  .then((caso) => {
    encerrarCarregando();
    el("num-validade").textContent = caso.validade_ate;
    el("rodape-validade").textContent =
      "base " + caso.versao + " válida até " + caso.validade_ate + " · fonte: " + caso.fonte.data;
  })
  .catch(() => {
    encerrarCarregando();
    el("num-validade").textContent = "indisponível";
    el("rodape-validade").textContent = "base indisponível no momento";
  });

passarPeloFunil();
