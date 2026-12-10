# Carrex Fichas — Projeto Integrador (Desenvolvimento de Sistemas · CEUB 2026/2)

O Carrex Fichas acompanha cada ficha de coleta ou entrega de uma transportadora pequena, na rota Goiânia ⇄ Brasília. A ficha segue do papel até a baixa do frete, com:

- estados controlados (máquina de estados);
- acesso por perfil: admin, motorista, ajudante e cliente;
- histórico de quem mudou o quê;
- API REST `/api/v1`, com um painel que consome essa API.

É um projeto próprio (caminho B). Ele adapta o domínio do sistema Carrex, que está em uso real, para a stack e a estrutura do modelo OS_OFB_CEUB_FS.

**Autor:** Reuel Andre Amarro Santos · RA 56405607 · trabalho individual
**Repositório:** https://github.com/REUELAndre/carrex-fichas-projeto-integrador

## ▶ Como executar (professor)

Pré-requisito: **Python 3.10 ou mais novo** ([python.org/downloads](https://www.python.org/downloads/), marcando *Add python.exe to PATH*). Não precisa de banco de dados, Docker nem internet depois de instalar as dependências.

| Sistema | O que fazer |
|---|---|
| **Windows** | Dar dois cliques em **`executar.bat`** |
| **Linux / macOS** | `bash executar.sh` |

O script cria o ambiente virtual, instala as dependências, roda os **90 testes**, carrega dados de demonstração e abre **http://127.0.0.1:5000** no navegador.

| Entrar como | E-mail | Senha |
|---|---|---|
| **Professor** (perfil administrador) | **`professor@carrex.local`** | **`ProfCeub2026`** |
| Administrador do sistema | `admin@carrex.local` | `Professor2026` |
| Motorista | `joao@carrex.local` | `Demo2026Carrex` |
| Cliente | `contato@alfa.local` | `Demo2026Carrex` |

Essas senhas existem só nos dados de demonstração (`seed_demo.py` e `executar.bat`). O código não tem senha fixa (Book, Ficha 17, OWASP A07). Para recomeçar do zero, apague `mvp\src\instance\carrex.db`.

## Dados fictícios

Esta é uma **cópia adaptada** para fins acadêmicos. Nenhum dado real da transportadora foi copiado. Os colaboradores (João, Pedro, Ana), os clientes (Comercial Alfa, Distribuidora Beta), os CNPJs, os e-mails `@carrex.local` e os valores de frete são **inventados** e são criados pelo `mvp/src/seed_demo.py`. O sistema original da empresa não faz parte deste repositório e não foi alterado.

| | |
|---|---|
| **Book (Fichas 1–20)** | [`book/00_INDICE.md`](book/00_INDICE.md) |
| **Código (MVP)** | [`mvp/`](mvp/) — Python 3.12 · Flask · Flask-SQLAlchemy · SQLite · pytest |
| **Guia de reprodução** | [`book/19_Guia_Reproducao.md`](book/19_Guia_Reproducao.md) |
| **Notas da versão** | [`CHANGELOG.md`](CHANGELOG.md) |
| **Evidências** | [`evidencias/`](evidencias/): saídas do pytest por incremento e prints das telas |

## Começo rápido

| Passo | Comando | Resultado esperado |
|---|---|---|
| 1. Ambiente | `cd mvp` e `python -m venv .venv` e `.\.venv\Scripts\Activate.ps1` | prompt com `(.venv)` |
| 2. Dependências | `python -m pip install -r requirements.txt` | Flask, Flask-SQLAlchemy e pytest instalados |
| 3. Testes | `python -m pytest -q` | `90 passed` |
| 4. Senha do admin | `$env:CARREX_ADMIN_SENHA = "MinhaSenha2026"` | — |
| 5. Dados de demonstração | `cd src` e `python seed_demo.py` | 5 fichas, 2 rotas, equipe e cliente |
| 6. Executar | `python app.py` | `http://127.0.0.1:5000` |

Para subir com Docker: `docker compose up -d --build`, dentro de `mvp/`, depois de copiar `.env.example` para `.env`.

### Usuários de demonstração

Todos são criados pelo `seed_demo.py` e usam a senha `Demo2026Carrex`. O admin usa a senha definida em `CARREX_ADMIN_SENHA`.

| E-mail | Perfil | Pode |
|---|---|---|
| `admin@carrex.local` | admin | tudo |
| `joao@carrex.local` | motorista | ver e registrar resultados só da rota “GYN → BSB manhã” |
| `ana@carrex.local` | ajudante | o mesmo, na rota em que é ajudante |
| `pedro@carrex.local` | motorista | só a rota “BSB → GYN tarde” |
| `contato@alfa.local` | cliente | ver só as fichas da Comercial Alfa, sem alterar |

## Estrutura

```
mvp/src/servicos.py   regra de negócio pura: máquina de estados e perfis (ADR-001/002)
mvp/src/models.py     persistência (SQLAlchemy/SQLite)
mvp/src/seguranca.py  hash scrypt, CSRF, cabeçalhos, rate limit (OWASP)
mvp/src/app.py        rotas Flask (só orquestram)
mvp/src/api.py        API REST /api/v1 (ADR-005)
mvp/src/templates/    telas Jinja
mvp/src/static/       CSS e painel.js
mvp/tests/            pytest: servicos, fluxo, seguranca, api, crud
book/                 Fichas 1–20 (o Book)
docs/                 ADRs, diagramas, contrato da API (OpenAPI), quadro de tarefas e Kit de Artefatos
evidencias/           saídas do pytest e prints
ferramentas/          geração dos PDFs e do zip de entrega (não é preciso para executar o sistema)
```

## API v1

| Método | Rota | Quem | Respostas |
|---|---|---|---|
| GET | `/api/v1/fichas[?status=EM_ROTA]` | admin vê tudo; motorista e ajudante, a própria rota; cliente, as próprias fichas | 200 · 400 · 401 |
| POST | `/api/v1/fichas` (JSON da ficha) | admin | 201 + `Location` · 400 · 403 |
| GET | `/api/v1/fichas/{id}` | idem | 200 · 403 · 404 |
| DELETE | `/api/v1/fichas/{id}` | admin, só ficha PENDENTE | 204 · 403 · 404 · 409 |
| PATCH | `/api/v1/fichas/{id}/status`, corpo `{"status":"ENTREGUE"}`, cabeçalho `X-CSRF-Token` | conforme a máquina de estados | 200 · 400 · 403 · 404 · 409 |
| GET | `/api/v1/resumo` | idem | 200 (totais para o painel) |

## Histórico

| Tag | Entrega | Testes |
|---|---|---|
| `inc1` | Emitir e listar fichas, login e SQLite | 13 |
| `inc2` | Máquina de estados, perfis, rotas, histórico, baixa e correções OWASP | 56 |
| `v1.0` | API v1, painel, Docker e documentação | 69 |
| `v1.1` | CRUD completo (editar e excluir com regra de negócio) e atividades do Ciclo 1 | 90 |

CEUB · Professor Uender Amaral
