// Painel: consome a API v1 (sem acesso direto ao banco). Sem innerHTML com dado do usuário (XSS).
(function () {
  const csrf = document.querySelector('meta[name="csrf-token"]').content;
  const ANDAMENTO = ["PENDENTE", "EM_ROTA", "TENTATIVA", "PROBLEMA", "NA_BASE"];
  const RAPIDA = { ENTREGA: "ENTREGUE", COLETA: "COLETADO" };

  function el(tag, texto, classe) {
    const e = document.createElement(tag);
    if (texto !== undefined) e.textContent = texto;
    if (classe) e.className = classe;
    return e;
  }

  function mostrar(msg) {
    const p = document.getElementById("mensagem");
    p.textContent = msg;
    p.hidden = !msg;
  }

  async function carregar() {
    const [resumo, fichas] = await Promise.all([
      fetch("/api/v1/resumo").then(r => r.json()),
      fetch("/api/v1/fichas").then(r => r.json()),
    ]);

    const cards = document.getElementById("cards");
    cards.replaceChildren();
    const itens = [["Total", resumo.total], ["Em rota", resumo.por_estado.EM_ROTA],
                   ["Pendentes", resumo.por_estado.PENDENTE], ["Com problema", resumo.por_estado.PROBLEMA + resumo.por_estado.TENTATIVA],
                   ["Frete a receber", "R$ " + resumo.frete_a_receber.toFixed(2)]];
    for (const [rotulo, valor] of itens) {
      const c = el("div", undefined, "card");
      c.append(el("div", rotulo), el("div", String(valor), "valor"));
      cards.append(c);
    }

    const corpo = document.getElementById("andamento");
    corpo.replaceChildren();
    const abertas = fichas.filter(f => ANDAMENTO.includes(f.status));
    if (!abertas.length) {
      const tr = el("tr"); const td = el("td", "Nenhuma ficha em andamento."); td.colSpan = 6; tr.append(td); corpo.append(tr);
    }
    for (const f of abertas) {
      const tr = el("tr");
      tr.append(el("td", String(f.numero)), el("td", f.tipo), el("td", f.destinatario), el("td", f.rota || "—"));
      const st = el("td"); st.append(el("span", f.status, "estado estado-" + f.status.toLowerCase())); tr.append(st);
      const acao = el("td");
      if (f.status === "EM_ROTA") {
        const b = el("button", "Marcar " + RAPIDA[f.tipo]);
        b.addEventListener("click", () => mudar(f.id, RAPIDA[f.tipo]));
        acao.append(b);
      }
      tr.append(acao);
      corpo.append(tr);
    }
  }

  async function mudar(id, status) {
    const r = await fetch("/api/v1/fichas/" + id + "/status", {
      method: "PATCH",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
      body: JSON.stringify({ status }),
    });
    const corpo = await r.json();
    mostrar(r.ok ? "Ficha " + corpo.numero + " agora está " + corpo.status + "." : "Não foi possível: " + corpo.erro);
    carregar();
  }

  carregar().catch(() => mostrar("Falha ao carregar a API."));
})();
