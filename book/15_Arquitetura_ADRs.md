# Ficha 15 — Arquitetura e ADRs

Referências: SOMMERVILLE (2018), 6.3.1 (arquitetura em camadas), p. 156; MARTIN (2019), *Arquitetura Limpa*; formato de ADR conforme *architectural-decision-records* (AWS Prescriptive Guidance) e o modelo `ADR-000` do OS_OFB — Contexto · Decisão · Alternativas · Consequências · Fundamentação.

Cada ADR também está num arquivo próprio em [`docs/adr/`](../docs/adr/), e o contrato da API está em [`docs/api/`](../docs/api/contrato_api_v1.md) (OpenAPI 3).

## Diagrama de camadas

```mermaid
flowchart TB
    subgraph Apresentacao["Apresentação (detalhe)"]
        T["Telas Jinja: /fichas, /rotas, /clientes, /usuarios"]
        P["/painel + painel.js (fetch)"]
        A["api.py — Blueprint /api/v1"]
    end
    subgraph Rotas["Orquestração"]
        R["app.py — rotas Flask"]
        S["seguranca.py — hash, CSRF, cabeçalhos, rate limit"]
    end
    subgraph Regra["Regra de negócio (núcleo)"]
        N["servicos.py — máquina de estados, perfis, validações (funções puras)"]
    end
    subgraph Dados["Persistência (detalhe)"]
        M["models.py — SQLAlchemy"]
    end
    DB[("SQLite carrex.db")]
    T --> R
    P -- JSON --> A
    A --> R
    R --> S
    R --> N
    R --> M --> DB
```

Regra de dependência: `servicos.py` não importa Flask nem SQLAlchemy — por isso é testado em milissegundos (`test_servicos.py`, 31 testes; `test_crud.py` cobre a regra de edição e exclusão).

## Estrutura de pastas (mesma do OS_OFB)

```
mvp/src/servicos.py   regra pura (ADR-001)
mvp/src/models.py     persistência
mvp/src/seguranca.py  controles OWASP
mvp/src/app.py        rotas (só orquestram)
mvp/src/api.py        /api/v1 (ADR-005)
mvp/src/templates/    telas
mvp/tests/            pytest
```

---

## ADR-001
**Regra de negócio fora da rota, em `servicos.py`** · Status: Aceita · Data: 20/10/2026

- **Contexto:** se a regra mora na rota Flask, só dá para testar subindo servidor e banco, e a API teria de copiar a regra.
- **Decisão:** toda regra (validação, máquina de estados, quem pode o quê) fica em funções puras em `servicos.py`; as rotas só traduzem HTTP ↔ chamada.
- **Alternativas:** regra na rota (rápido de escrever, impossível testar isolado); regra no modelo SQLAlchemy (amarra regra ao banco).
- **Consequências:** (+) tela e API usam a mesma função `transicionar`; (+) testes rápidos. (−) uma camada a mais para quem está começando.
- **Fundamentação:** SOMMERVILLE (2018), 6.3.1, p. 156; MARTIN (2019).

## ADR-002
**Máquina de estados explícita com perfis por transição** · Status: Aceita · Data: 03/11/2026

- **Contexto:** no Carrex original qualquer estado ia para qualquer outro; ficha entregue podia voltar a pendente sem rastro (risco à H2).
- **Decisão:** dicionário `TRANSICOES[(de, para)] = perfis` + regras de domínio (coleta ≠ entrega, EM_ROTA exige rota, motorista só na própria rota); exceção `AcessoNegadoError` (403) separada de `RegraNegocioError` (409).
- **Alternativas:** campo livre de status com validação só na tela (contornável por requisição direta); biblioteca de state machine (dependência para 9 estados).
- **Consequências:** (+) a tela só mostra botões válidos (`acoes_disponiveis`); (+) histórico registra cada transição. (−) erro de digitação no admin exige cancelar e emitir de novo.
- **Fundamentação:** SOMMERVILLE (2018), 5.4.2; padrão do `servicos.transicionar` do OS_OFB.

## ADR-003
**Refazer o Carrex em Flask em vez de reaproveitar o código Java** · Status: Aceita · Data: 24/11/2026

- **Contexto:** o autor já tinha o Carrex real em Java/Spring Boot (≈ 220 classes, PIX, IA, ponto, frota). Copiá-lo inteiro trazia muito além do MVP, exigia MySQL e JDK 21 e fugia da stack de referência da disciplina.
- **Decisão:** reescrever o **núcleo** (fichas, clientes, rotas, perfis, estados, baixa) em Python/Flask/SQLAlchemy/SQLite/pytest, na estrutura do OS_OFB. O código Java fica fora do repositório, como referência de domínio.
- **Alternativas:** manter Java e só enxugar (stack diferente da aula; reprodução mais pesada).
- **Consequências:** (+) qualquer pessoa reproduz com `pip install` e `pytest`; (+) MVP pequeno e defensável. (−) recursos do Carrex real (PIX, IA) ficam fora.
- **Fundamentação:** GOTHELF & SEIDEN (2022), cap. 6 (MVP como menor experimento); Projeto Integrador v2, slide 11 (ferramentas de referência).

## ADR-004
**SQLite com caminho configurável por variável de ambiente** · Status: Aceita · Data: 10/11/2026

- **Contexto:** o MVP precisa persistir após reinício (critério 7) e ser reproduzível sem instalar servidor de banco.
- **Decisão:** SQLite via SQLAlchemy; `CARREX_DB` muda o caminho (no Docker, volume `dados`). Testes usam um arquivo temporário por teste.
- **Alternativas:** MySQL como no Carrex Java (exige servidor e senha); banco em memória também em produção (perde dados).
- **Consequências:** (+) zero instalação; (+) trocar para PostgreSQL é só mudar a URI. (−) SQLite não serve para muitos acessos simultâneos — aceitável para uma transportadora pequena.
- **Fundamentação:** Unidade 5 — Full Stack e Persistência (CEUB).

## ADR-005
**API REST versionada `/api/v1` reaproveitando a mesma regra** · Status: Aceita · Data: 08/12/2026

- **Contexto:** H4 pede integração (painel) sem duplicar regra nem acessar o banco direto.
- **Decisão:** Blueprint `api.py` com `GET /fichas`, `POST /fichas` (201 + Location), `GET /fichas/{id}`, `PATCH /fichas/{id}/status`, `DELETE /fichas/{id}` (204, ou 409 se a ficha já saiu), `GET /resumo`; autenticação pela sessão; `PATCH` exige `X-CSRF-Token`; JSON sem telefone do destinatário; 401/403/404/409 com corpo JSON.
- **Alternativas:** token Bearer/JWT (complexidade sem necessidade com um único front); GraphQL (sem ganho para 4 operações).
- **Consequências:** (+) o painel funciona sob CSP `script-src 'self'` sem script inline; (+) versão `v1` permite evoluir sem quebrar. (−) integrações de terceiros precisariam de token próprio (backlog).
- **Fundamentação:** FERREIRA (2021), *API e web services*; OWASP API Security.
