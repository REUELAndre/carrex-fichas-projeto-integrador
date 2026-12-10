# Ficha 14 — Modelo de dados e máquina de estados

Referências: SOMMERVILLE (2018), 5.4.2 (modelos de estado), p. 137–138, Fig. 5.16; PRESSMAN & MAXIM (2021), 8.5.

Os diagramas desta ficha também estão separados em [`docs/diagramas/`](../docs/diagramas/).

## Modelo de dados

Definido em `mvp/src/models.py` (SQLAlchemy); o banco SQLite é criado por `db.create_all()`.

```mermaid
erDiagram
    CLIENTE ||--o{ FICHA : "contrata"
    CLIENTE ||--o{ USUARIO : "acesso do cliente"
    USUARIO ||--o{ ROTA : "dirige (motorista_id)"
    USUARIO ||--o{ ROTA : "ajuda (ajudante_id)"
    ROTA ||--o{ FICHA : "leva"
    FICHA ||--o{ HISTORICO_STATUS : "registra"
    USUARIO ||--o{ HISTORICO_STATUS : "executa"
    USUARIO {
        int id PK
        string nome
        string email UK
        string senha_hash "scrypt + sal"
        string perfil "admin|motorista|ajudante|cliente"
        bool ativo
        int cliente_id FK "so perfil cliente"
    }
    CLIENTE {
        int id PK
        string nome
        string documento
        string cidade
    }
    ROTA {
        int id PK
        date data
        string descricao
        int motorista_id FK
        int ajudante_id FK
    }
    FICHA {
        int id PK
        int numero "unico por direcao"
        string tipo "COLETA|ENTREGA"
        string direcao "GYN_BSB|BSB_GYN"
        string status
        string destinatario
        string destinatario_telefone "nao sai na API"
        string cidade
        float valor_frete
        bool frete_pago
        datetime criado_em
        datetime finalizado_em
        int cliente_id FK
        int rota_id FK
    }
    HISTORICO_STATUS {
        int id PK
        int ficha_id FK
        string de
        string para
        int usuario_id FK
        datetime em
    }
```

Restrição de unicidade: `(direcao, numero)` — cada direção tem sua sequência (regra herdada do Carrex).

## Máquina de estados da ficha

Implementada em `servicos.TRANSICOES` / `servicos.transicionar()`; provada em `tests/test_servicos.py`.

```mermaid
stateDiagram-v2
    [*] --> PENDENTE : emitir
    PENDENTE --> EM_ROTA : sair (admin, exige rota)
    PENDENTE --> NA_BASE : guardar (admin)
    EM_ROTA --> ENTREGUE : entregar (campo, so ENTREGA)
    EM_ROTA --> COLETADO : coletar (campo, so COLETA)
    EM_ROTA --> TENTATIVA : ausente (campo)
    EM_ROTA --> PROBLEMA : avaria/recusa (campo)
    EM_ROTA --> PENDENTE : desfaz saida (admin)
    EM_ROTA --> NA_BASE : volta para base (admin)
    TENTATIVA --> EM_ROTA : nova tentativa (campo)
    TENTATIVA --> PROBLEMA : (campo)
    TENTATIVA --> NA_BASE : (admin)
    PROBLEMA --> EM_ROTA : (admin)
    PROBLEMA --> NA_BASE : (admin)
    NA_BASE --> EM_ROTA : (admin)
    NA_BASE --> RETIRADO_NA_BASE : cliente buscou (admin)
    ENTREGUE --> [*]
    COLETADO --> [*]
    RETIRADO_NA_BASE --> [*]
    CANCELADO --> [*]
```

Além do diagrama: **qualquer estado não final → CANCELADO, só admin.** Estados finais (ENTREGUE, COLETADO, RETIRADO_NA_BASE, CANCELADO) não saem mais.

## Regras de acesso

| Ação | admin | motorista / ajudante | cliente |
|---|---|---|---|
| Ver ficha | todas | só da própria rota | só do próprio cliente (sem telefone) |
| ENTREGUE, COLETADO, TENTATIVA, PROBLEMA; TENTATIVA → EM_ROTA | ✔ | ✔ (só própria rota) | ✘ 403 |
| Demais transições e CANCELADO | ✔ | ✘ 403 | ✘ 403 |
| Emitir ficha, clientes, rotas, usuários, baixa do frete | ✔ | ✘ 403 | ✘ 403 |
| Editar ou excluir ficha (CRUD) | ✔ só se PENDENTE; depois disso → CANCELADO | ✘ 403 | ✘ 403 |

Transição fora do diagrama → mensagem na tela / **409** na API, para qualquer perfil.
