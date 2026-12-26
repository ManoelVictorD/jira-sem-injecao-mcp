"""Estados da UI da demo (A95/F75): carregando, vazio e erro exercitados.

Executa o ``docs/app.js`` real em Node sobre um DOM mínimo (sem
reimplementar a lógica): o fetch da base do caso fica pendente para
provar o estado carregando (skeleton + aria-busy), depois resolve;
intenção sem ticket demo prova o estado vazio com próxima ação; projeto
fora da allowlist e fetch rejeitado provam o estado de erro/bloqueio.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

HARNESS_JS = r"""
const fs = require("fs");
const assert = require("assert");

class Elemento {
  constructor(tag) {
    this.tagName = tag; this.children = []; this._texto = "";
    this.className = ""; this.value = ""; this.atributos = {};
    this.ouvintes = {};
    const self = this;
    this.classList = {
      add(c) { if (!self.className.split(" ").includes(c)) self.className = (self.className + " " + c).trim(); },
      remove(c) { self.className = self.className.split(" ").filter((x) => x && x !== c).join(" "); },
      contains(c) { return self.className.split(" ").includes(c); },
    };
  }
  set textContent(v) { this._texto = String(v); this.children = []; }
  get textContent() {
    return this._texto + this.children.map((c) => c.textContent).join("");
  }
  appendChild(filho) { this.children.push(filho); return filho; }
  prepend(filho) { this.children.unshift(filho); }
  removeChild(filho) { this.children = this.children.filter((c) => c !== filho); }
  get lastChild() { return this.children[this.children.length - 1]; }
  replaceChildren() { this.children = []; this._texto = ""; }
  addEventListener(tipo, fn) { this.ouvintes[tipo] = fn; }
  setAttribute(nome, valor) { this.atributos[nome] = valor; }
  getAttribute(nome) { return this.atributos[nome]; }
  removeAttribute(nome) { delete this.atributos[nome]; }
  hasAttribute(nome) { return nome in this.atributos; }
}

function montarDom() {
  const ids = ["campo-projeto", "campo-status", "campo-texto", "campo-ordenacao",
    "veredito", "consulta", "resultado", "tickets", "auditoria", "form-intencao",
    "btn-ataque-or", "btn-ataque-aspas", "btn-ataque-curinga", "btn-ataque-projeto",
    "num-validade", "rodape-validade"];
  const elementos = {};
  for (const id of ids) elementos[id] = new Elemento("div");
  elementos["campo-projeto"].value = "SUP";
  elementos["campo-status"].value = "Em andamento";
  elementos["campo-texto"].value = "fila de atendimento";
  elementos["campo-ordenacao"].value = "atualizado_desc";
  // Estado inicial do index.html: carregando com skeleton + aria-busy.
  for (const id of ["num-validade", "rodape-validade"]) {
    elementos[id].className = "carregando-skeleton";
    elementos[id].setAttribute("aria-busy", "true");
  }
  elementos["num-validade"].textContent = "carregando…";
  return elementos;
}

async function rodar(cenarioFetch) {
  const elementos = montarDom();
  global.document = {
    getElementById: (id) => elementos[id],
    createElement: (tag) => new Elemento(tag),
    createTextNode: (texto) => ({ textContent: texto }),
  };
  let resolverFetch;
  global.fetch = () => cenarioFetch === "erro"
    ? Promise.reject(new Error("rede fora"))
    : new Promise((resolve) => { resolverFetch = resolve; });
  const codigo = fs.readFileSync(process.argv[1], "utf8");
  eval(codigo);
  return { elementos, resolver: () => resolverFetch({
    json: async () => ({ validade_ate: "2027-01-15", versao: "1.0",
      fonte: { data: "2026-12-15" } }),
  }) };
}

(async () => {
  // Carregando: fetch pendente mantém skeleton + aria-busy.
  let { elementos, resolver } = await rodar("ok");
  assert.strictEqual(elementos["num-validade"].textContent, "carregando…");
  assert.ok(elementos["num-validade"].classList.contains("carregando-skeleton"));
  assert.strictEqual(elementos["num-validade"].getAttribute("aria-busy"), "true");
  resolver();
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(elementos["num-validade"].textContent, "2027-01-15");
  assert.ok(!elementos["num-validade"].hasAttribute("aria-busy"));
  assert.ok(!elementos["num-validade"].classList.contains("carregando-skeleton"));

  // Vazio: status sem ticket demo mostra estado vazio com próxima ação.
  elementos["campo-status"].value = "Concluído";
  elementos["form-intencao"].ouvintes.submit({ preventDefault() {} });
  const tickets = elementos["tickets"].children;
  assert.strictEqual(tickets.length, 1);
  assert.strictEqual(tickets[0].className, "vazio");
  assert.match(tickets[0].textContent, /estado vazio/);
  assert.match(tickets[0].textContent, /passe pelo funil de novo/);

  // Erro/bloqueio: projeto fora da allowlist, nenhum ticket, veredito claro.
  elementos["campo-projeto"].value = "FIN";
  elementos["form-intencao"].ouvintes.submit({ preventDefault() {} });
  assert.match(elementos["veredito"].textContent, /BLOQUEADO/);
  assert.strictEqual(elementos["tickets"].children[0].className, "vazio");

  // Erro de fetch da base: sai do carregando para "indisponível".
  ({ elementos } = await rodar("erro"));
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(elementos["num-validade"].textContent, "indisponível");
  assert.ok(!elementos["num-validade"].hasAttribute("aria-busy"));

  console.log("estados carregando/vazio/erro OK");
})().catch((erro) => { console.error(erro); process.exit(1); });
"""


def test_estados_carregando_vazio_erro_da_demo():
    node = shutil.which("node")
    assert node, "node é obrigatório para exercitar o app.js da demo (CI ubuntu o traz)"
    resultado = subprocess.run(  # noqa: S603 - binário resolvido, sem shell
        [node, "-e", HARNESS_JS, str(RAIZ / "docs" / "app.js")],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    assert "estados carregando/vazio/erro OK" in resultado.stdout


def test_numeros_sem_nowrap_para_nao_deslocar_o_hero():
    """Regressão CLS 26/12/2026: .numeros dd com white-space: nowrap fazia
    o skeleton "carregando base…" forçar a coluna do hero além da tela em
    1024px; ao resolver o fetch, tudo encolhia (CLS 0,136 > 0,1)."""
    css = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")
    regra = css.split(".numeros dd {", 1)[1].split("}", 1)[0]
    assert "white-space" not in regra.split("*/", 1)[-1]
