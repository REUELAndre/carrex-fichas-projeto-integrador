# Ficha 16 — Registro de incremento (planejado × entregue, go/no-go)

Referência: PRESSMAN & MAXIM (2021), cap. 4, 4.5–4.7 — cada protótipo volta à avaliação e termina em decisão registrada.

Cada incremento tem uma tag no Git, e cada link abaixo abre o código exatamente como ele foi entregue:

| Versão | Código nessa versão | Notas da versão |
|---|---|---|
| `inc1` | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/tree/inc1 | Incremento 1 (CHANGELOG) |
| `inc2` | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/tree/inc2 | Incremento 2 (CHANGELOG) |
| `v1.0` | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/tree/v1.0 | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/releases/tag/v1.0 |
| `v1.1` | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/tree/v1.1 | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/releases/tag/v1.1 |
| `v1.2` | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/tree/v1.2 | https://github.com/REUELAndre/carrex-fichas-projeto-integrador/releases/tag/v1.2 |

## Incremento 1 — emitir e listar (H1) · tag `inc1`

| | |
|---|---|
| **Planejado** | Emitir ficha com cliente e frete; listar com estado; login; persistência |
| **Entregue** | `servicos.validar_ficha`, `estado_inicial`, `proximo_numero` (sequência por direção); telas de login, clientes, nova ficha e lista; SQLite |
| **Evidência** | `python -m pytest -q` → **13 passed** (`evidencias/pytest_inc1.txt`); teste de persistência sobe a aplicação duas vezes sobre o mesmo banco |
| **Desvios / dívida** | Para ir rápido, o incremento usou o padrão do esqueleto OS_OFB: `SECRET_KEY` fixa no código, admin com senha `1234`, sem CSRF e sem perfis. Registrado como risco para o Incremento 2 (ver Ficha 17 — é o “antes” da evidência OWASP). |
| **Decisão** | **Go** técnico. Confirmação de H1 com usuário na Ficha 18. |

## Incremento 2 — estados, perfis e segurança (H2, H3) · tag `inc2`

| | |
|---|---|
| **Planejado** | Máquina de estados; rotas; acesso por papel; correção dos riscos do Incremento 1 |
| **Entregue** | `TRANSICOES` com perfis; regras de domínio; rotas com motorista e ajudante; histórico de status; baixa do frete; perfil cliente; `seguranca.py` (scrypt, sem senha padrão, `SECRET_KEY` por ambiente, CSRF, cabeçalhos, rate limit no login, senha forte) |
| **Evidência** | **56 passed** (`evidencias/pytest_inc2.txt`) |
| **Desvios** | Faltava a transição EM_ROTA → NA_BASE (motorista volta com a carga); um teste vermelho revelou a lacuna e ela foi incluída antes do commit |
| **Decisão** | **Go** — nenhuma transição indevida passou nos testes (critério da Ficha 12). |

## Incremento 3 — API, painel e release (H4) · tag `v1.0`

| | |
|---|---|
| **Planejado** | `/api/v1`, tela consumindo a API, release v1.0, guia de reprodução |
| **Entregue** | `api.py` (4 endpoints); `/painel` com `painel.js` (só `fetch`); `Dockerfile` + `docker-compose.yml` com volume; `seed_demo.py`; `rodar.cmd`; README, CHANGELOG, Ficha 19 |
| **Evidência** | **69 passed** (`evidencias/pytest_v1.0.txt`); sistema executado localmente e navegado como admin e como motorista ([prints](../evidencias/prints/)) |
| **Desvios** | Horário do histórico saía em UTC (padrão do SQLite); corrigido para hora local do servidor |
| **Decisão** | **Go condicionado** para o Demo Day: falta a reprodução por outra pessoa seguindo a Ficha 19 (registrar abaixo). |

## Versão 1.1 — CRUD completo (exigência da Unidade 5) · tag `v1.1`

| | |
|---|---|
| **Motivo** | Ao conferir as atividades do Ciclo 1, a Unidade 5 pedia CRUD completo com regra de negócio; o MVP só criava e listava fichas |
| **Entregue** | Editar e excluir ficha (tela e `POST`/`DELETE` na API), com a regra: só admin e só ficha PENDENTE — depois disso, CANCELADO |
| **Evidência** | **90 passed** (`evidencias/pytest_v1.1.txt`); 21 testes novos em `test_crud.py` |
| **Decisão** | **Go** |

### Registro da reprodução por outra pessoa (preencher)

| Quem reproduziu | Data | Máquina/SO | Tempo até `pytest` verde | Tempo até a tela de login | Problemas | Resultado |
|---|---|---|---|---|---|---|
| | | | | | | |
