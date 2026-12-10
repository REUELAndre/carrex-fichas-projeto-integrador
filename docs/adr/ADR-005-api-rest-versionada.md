# ADR-005 — API REST versionada /api/v1 reaproveitando a mesma regra

Origem: Book, Ficha 15. Formato: Contexto · Decisão · Alternativas · Consequências · Fundamentação (modelo ADR-000 do OS_OFB e AWS Prescriptive Guidance).

**API REST versionada `/api/v1` reaproveitando a mesma regra** · Status: Aceita · Data: 08/12/2026

- **Contexto:** H4 pede integração (painel) sem duplicar regra nem acessar o banco direto.
- **Decisão:** Blueprint `api.py` com `GET /fichas`, `POST /fichas` (201 + Location), `GET /fichas/{id}`, `PATCH /fichas/{id}/status`, `DELETE /fichas/{id}` (204, ou 409 se a ficha já saiu), `GET /resumo`; autenticação pela sessão; `PATCH` exige `X-CSRF-Token`; JSON sem telefone do destinatário; 401/403/404/409 com corpo JSON.
- **Alternativas:** token Bearer/JWT (complexidade sem necessidade com um único front); GraphQL (sem ganho para 4 operações).
- **Consequências:** (+) o painel funciona sob CSP `script-src 'self'` sem script inline; (+) versão `v1` permite evoluir sem quebrar. (−) integrações de terceiros precisariam de token próprio (backlog).
- **Fundamentação:** FERREIRA (2021), *API e web services*; OWASP API Security.
