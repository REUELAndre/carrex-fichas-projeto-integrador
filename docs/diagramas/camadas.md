# Diagrama de camadas

Origem: Book, Ficha 15. O GitHub desenha o diagrama a partir do código Mermaid abaixo.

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
