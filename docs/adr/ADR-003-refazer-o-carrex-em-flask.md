# ADR-003 — Refazer o Carrex em Flask em vez de reaproveitar o código Java

Origem: Book, Ficha 15. Formato: Contexto · Decisão · Alternativas · Consequências · Fundamentação (modelo ADR-000 do OS_OFB e AWS Prescriptive Guidance).

**Refazer o Carrex em Flask em vez de reaproveitar o código Java** · Status: Aceita · Data: 24/11/2026

- **Contexto:** o autor já tinha o Carrex real em Java/Spring Boot (≈ 220 classes, PIX, IA, ponto, frota). Copiá-lo inteiro trazia muito além do MVP, exigia MySQL e JDK 21 e fugia da stack de referência da disciplina.
- **Decisão:** reescrever o **núcleo** (fichas, clientes, rotas, perfis, estados, baixa) em Python/Flask/SQLAlchemy/SQLite/pytest, na estrutura do OS_OFB. O código Java fica fora do repositório, como referência de domínio.
- **Alternativas:** manter Java e só enxugar (stack diferente da aula; reprodução mais pesada).
- **Consequências:** (+) qualquer pessoa reproduz com `pip install` e `pytest`; (+) MVP pequeno e defensável. (−) recursos do Carrex real (PIX, IA) ficam fora.
- **Fundamentação:** GOTHELF & SEIDEN (2022), cap. 6 (MVP como menor experimento); Projeto Integrador v2, slide 11 (ferramentas de referência).
