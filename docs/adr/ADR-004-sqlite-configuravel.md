# ADR-004 — SQLite com caminho configurável por variável de ambiente

Origem: Book, Ficha 15. Formato: Contexto · Decisão · Alternativas · Consequências · Fundamentação (modelo ADR-000 do OS_OFB e AWS Prescriptive Guidance).

**SQLite com caminho configurável por variável de ambiente** · Status: Aceita · Data: 10/11/2026

- **Contexto:** o MVP precisa persistir após reinício (critério 7) e ser reproduzível sem instalar servidor de banco.
- **Decisão:** SQLite via SQLAlchemy; `CARREX_DB` muda o caminho (no Docker, volume `dados`). Testes usam um arquivo temporário por teste.
- **Alternativas:** MySQL como no Carrex Java (exige servidor e senha); banco em memória também em produção (perde dados).
- **Consequências:** (+) zero instalação; (+) trocar para PostgreSQL é só mudar a URI. (−) SQLite não serve para muitos acessos simultâneos — aceitável para uma transportadora pequena.
- **Fundamentação:** Unidade 5 — Full Stack e Persistência (CEUB).
