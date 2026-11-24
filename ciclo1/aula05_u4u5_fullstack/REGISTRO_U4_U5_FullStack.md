# Aula 5 · Unidades 4 e 5 — Arquitetura de Aplicações e Full Stack com Persistência

**Modelo do professor:** OS_OFB_CEUB_FS (Flask, SQLAlchemy, SQLite, REST, Git), pacote `OS_OFB_CEUB_FS_i.zip` distribuído pelo professor (não incluído aqui).
**Aplicação ao projeto:** o Carrex Fichas segue a mesma arquitetura em camadas e entrega o CRUD completo com regra de negócio.

Leituras: MARTIN (2009), *Código Limpo*; MARTIN (2019), *Arquitetura Limpa*; FERREIRA (2021), *API e web services*; PRIMO et al. (2022); SOMMERVILLE (2018), 6.3.1.

## 1. Modelo de referência executado

| Item | Resultado | Evidência |
|---|---|---|
| Testes do OS_OFB | **11 passed** | `evidencias/os_ofb_pytest.txt` |
| Estrutura estudada | `servicos.py` (regra pura) · `models.py` (persistência) · `app.py` (rotas que só orquestram) | pacote `OS_OFB_CEUB_FS_i.zip` |
| Decisão registrada | ADR-001: regra fora da rota | `docs/adr/` do pacote OS_OFB |

## 2. Unidade 4 — Arquitetura aplicada ao Carrex

O Carrex Fichas copia a separação em camadas do OS_OFB (Book, Ficha 15):

```
servicos.py   regra de negócio pura (máquina de estados, perfis, CRUD com regra)
models.py     persistência (SQLAlchemy) — “o banco é um detalhe” (Martin)
app.py        rotas Flask que só orquestram
api.py        contrato REST /api/v1
seguranca.py  controles OWASP
```

Decisões: **ADR-001** (regra fora da rota), **ADR-002** (máquina de estados), **ADR-004** (SQLite) e **ADR-005** (API versionada). Estão na Ficha 15 do Book.

## 3. Unidade 5 — Entregável e verificação

| Entregável (slide 32) | Peso | Onde está no Carrex | Prova |
|---|---|---|---|
| **CRUD completo** com regra de negócio | 30% | Criar (`/fichas/nova`, `POST /api/v1/fichas`) · Listar (`/fichas`, `GET /api/v1/fichas`) · Atualizar (`/fichas/<id>/editar`) · Excluir (`/fichas/<id>/excluir`, `DELETE /api/v1/fichas/<id>`) | `evidencias/carrex_test_crud.txt` (**21 passed**) |
| **Regra de domínio no CRUD** | (parte do CRUD) | Só o admin edita ou exclui, e **só ficha PENDENTE**. Ficha que já saiu não some: é **CANCELADA**, com histórico. É o “a OS aprovada não pode simplesmente desaparecer” da aula. | `test_so_ficha_pendente_e_alterada` (8 estados), `test_nao_exclui_ficha_em_rota`, `test_api_exclui_pendente_204_e_em_rota_409` |
| **Persistência** | 20% | SQLite via SQLAlchemy; número único por direção (`UniqueConstraint`) | `test_dado_persiste_apos_reiniciar` |
| **API REST** `/api/v1` com status corretos | 20% | 201 + `Location` na criação · 204 na exclusão · 400 dado inválido · 401 sem login · 403 perfil · 404 inexistente · 409 regra violada | `test_api.py` e `test_crud.py` |
| **Integração full stack** | 15% | O painel (`/painel`) consome a API com `fetch` e renderiza os dados | `test_painel_carrega_sem_script_inline` + print do painel |
| **Versionamento e testes** | 15% | Commits por incremento com tags `inc1`, `inc2`, `v1.0`, `v1.1`; suíte verde | `git log --oneline --decorate`; `python -m pytest -q` → **90 passed** |

## 4. Estação 8 da aula — entrega do incremento

```powershell
python -m pytest -q                 # 1. suíte verde
git add -A                          # 2. preparar
git commit -m "feat: CRUD de fichas com regra de domínio e API 201/204/409"   # 3. commit semântico
git tag -a v1.1 -m "CRUD completo"  # 4. marcar a versão
```
