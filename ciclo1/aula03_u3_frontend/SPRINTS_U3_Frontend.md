# Aula 3 · Unidade 3 — Conceitos e Tecnologias de Front-end (8 sprints)

O laboratório da aula construía o *Conecta Bairro*. Aqui a mesma jornada foi aplicada ao **Carrex**: uma vitrine pública com os serviços da transportadora (coleta, entrega, retirada na base…), em `carrex-vitrine/`.

Leituras: FLANAGAN (2013), *JavaScript: o guia definitivo*; FLATSCHART (2011), *HTML5*; SEGURADO (2016), *Projeto de interface com o usuário*.

| Sprint | Meta | DoD da aula | Arquivos | Evidência |
|---|---|---|---|---|
| 1 | Primeira página com identidade visual | Abre no navegador, tem identidade, legível no celular | `index.html`, `style.css` | cabeçalho azul em todos os prints |
| 2 | Catálogo responsivo de cartões | Cartões se reorganizam sozinhos (celular, tablet, desktop) | `style.css` (`grid` + `auto-fill/minmax`) | `evidencias/sprint2_grade_responsiva_celular.jpg` (tela de 430 px, 1 coluna) |
| 3 | Busca, contador, favoritos e tema | Busca em tempo real; contador; favoritos sem duplicar; tema alterna | `app.js` (eventos `input`/`click`, `Set` de favoritos, classe `escuro`) | `sprint3_busca_tema_escuro.jpg` (“anapolis” acha “Anápolis”: 1 de 6), `sprint3_favorito.jpg` |
| 4 | Dados fora do código com `fetch` | Trocar a fonte não muda a interface; falha é comunicada | `dados.json`, `carregar()` com `try/catch` | `sprint4_erro_tratado.jpg` (“Não foi possível carregar os serviços…”) |
| 5 | Componentes (Vue, sem instalar nada) | Mesmo comportamento do Sprint 3 sem mexer no DOM à mão | `componentes.html` (`v-model`, `v-for`, `computed`, componente `cartao-servico`) | `sprint5_componentes_vue.jpg` |
| 6 | Back-end próprio com API REST | `GET /servicos` no formato do `dados.json`; `/docs` abre; o front só troca a fonte | `backend/main.py` (FastAPI + CORS), `index.html?api=1` | `sprint6_dados_vindos_da_api.jpg`; log `GET /servicos 200`; `pytest_backend_sprint6.txt` (**6 passed**) |
| 7 | Conteinerizar o ambiente | Um comando sobe a API; ambiente idêntico ao reexecutar | `backend/Dockerfile`, `docker-compose.yml` | `docker compose up --build` → `http://localhost:8000/servicos` *(arquivos prontos; não executado aqui porque o Docker Desktop estava desligado)* |
| 8 | Código × low-code: decidir com critério | Quadro comparativo preenchido; decisão justificada | quadro abaixo | *a parte prática no Power Apps precisa ser feita na conta institucional do aluno* |

## Como rodar

```powershell
cd ciclo1\aula03_u3_frontend\carrex-vitrine
.\servir_front.cmd        # Sprints 1–5: http://127.0.0.1:8080
.\servir_api.cmd          # Sprint 6: API em http://127.0.0.1:8000 (abra o front com ?api=1)
```

## Decisões que valem para o projeto

- **XSS:** os cartões são montados com `createElement` e `textContent`, nunca com `innerHTML`. Isso adianta a defesa da Unidade 6, e o painel do Carrex Fichas usa a mesma regra.
- **Busca sem acento:** `normalize("NFD")` faz “anapolis” encontrar “Anápolis”, porque usuário de celular raramente digita acento.
- **Uma única fonte de dados trocável** (`FONTE`): é o mesmo princípio de “a tela só conversa com a API” que virou a hipótese H4 do Book.

## Sprint 8 — quadro de decisão: código × low-code

| Critério | Código (Sprints 1–7) | Low-code (Power Apps) |
|---|---|---|
| Tempo até o primeiro protótipo | horas | minutos |
| Controle de layout e acessibilidade | total | limitado aos componentes da plataforma |
| Regras de negócio complexas (máquina de estados da ficha, perfis por rota) | naturais em código e testáveis com pytest | possíveis, mas espalhadas em fórmulas e difíceis de testar |
| Custo | ferramentas gratuitas | licença por usuário |
| Hospedagem e dados | onde a equipe quiser (Docker) | dentro do ecossistema Microsoft |
| Versionamento e revisão (Git, commits por incremento) | sim | limitado |

**Decisão para o Carrex:** usar **código**. O núcleo do sistema é uma máquina de estados com regras por perfil, que precisa de testes automatizados e evidências de segurança, exigidos no Projeto Integrador. O low-code serviria para um protótipo descartável de tela em uma validação rápida com usuário (Ficha 18), não para o produto.
