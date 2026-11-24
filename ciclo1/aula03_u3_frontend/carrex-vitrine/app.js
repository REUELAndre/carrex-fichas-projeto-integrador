// Sprint 3 (interatividade) + Sprint 4 (dados externos com fetch) + Sprint 6 (fonte = API).
// Para trocar a fonte, mude só FONTE: a interface não muda (DoD do Sprint 4).
const FONTE = new URLSearchParams(location.search).get("api") === "1"
  ? "http://127.0.0.1:8000/servicos"   // Sprint 6: back-end FastAPI
  : "dados.json";                      // Sprint 4: arquivo de dados

let servicos = [];                     // Sprint 4: começa vazia; carregar() preenche
const favoritos = new Set();

const grade = document.getElementById("grade");
const busca = document.getElementById("busca");
const contador = document.getElementById("contador");
const listaFav = document.getElementById("lista-favoritos");
const erro = document.getElementById("erro");

function normalizar(t) {
  return t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
}

function cartao(s) {
  // createElement + textContent: nada de innerHTML com dados (prevenção de XSS, Unidade 6)
  const art = document.createElement("article");
  art.className = "cartao";
  const h3 = document.createElement("h3"); h3.textContent = s.nome;
  const p = document.createElement("p"); p.textContent = s.descricao;
  const tag = document.createElement("span"); tag.className = "etiqueta"; tag.textContent = s.tag;
  const preco = document.createElement("p"); preco.className = "preco"; preco.textContent = s.preco;
  const bt = document.createElement("button");
  bt.type = "button";
  bt.textContent = favoritos.has(s.nome) ? "★ Favorito" : "☆ Favoritar";
  bt.addEventListener("click", () => alternarFavorito(s.nome));
  art.append(h3, tag, p, preco, bt);
  return art;
}

function render() {
  const termo = normalizar(busca.value);
  const visiveis = servicos.filter(s => normalizar(`${s.nome} ${s.descricao} ${s.tag}`).includes(termo));
  grade.replaceChildren(...visiveis.map(cartao));
  contador.textContent = `${visiveis.length} de ${servicos.length} serviços`;
  listaFav.replaceChildren();
  if (!favoritos.size) {
    const li = document.createElement("li"); li.className = "vazio"; li.textContent = "Nenhum favorito ainda."; listaFav.append(li);
  }
  for (const nome of favoritos) {
    const li = document.createElement("li"); li.textContent = nome; listaFav.append(li);
  }
}

function alternarFavorito(nome) {           // Set: favoritos sem duplicar (DoD do Sprint 3)
  favoritos.has(nome) ? favoritos.delete(nome) : favoritos.add(nome);
  render();
}

busca.addEventListener("input", render);    // evento = sino da recepção
document.getElementById("tema").addEventListener("click", () => document.body.classList.toggle("escuro"));

async function carregar() {                 // Sprint 4: fetch com validação e tratamento de erro
  try {
    const resp = await fetch(FONTE, { cache: "no-cache" });  // sempre revalida: se a fonte cair, o usuário fica sabendo
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const dados = await resp.json();
    if (!Array.isArray(dados)) throw new Error("formato inesperado");
    servicos = dados;
    erro.hidden = true;
  } catch (e) {
    erro.textContent = `Não foi possível carregar os serviços (${e.message}). Tente novamente mais tarde.`;
    erro.hidden = false;
  }
  render();
}

carregar();
