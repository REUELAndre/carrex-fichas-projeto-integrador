# Modelo de dados (entidades e relacionamentos)

Origem: Book, Ficha 14 · implementado em `mvp/src/models.py`. O GitHub desenha o diagrama a partir do código Mermaid abaixo.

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
