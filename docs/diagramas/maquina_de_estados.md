# Máquina de estados da ficha

Origem: Book, Ficha 14 · implementada em `mvp/src/servicos.py` (`TRANSICOES`). O GitHub desenha o diagrama a partir do código Mermaid abaixo.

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
