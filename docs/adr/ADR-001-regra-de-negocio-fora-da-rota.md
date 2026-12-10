# ADR-001 — Regra de negócio fora da rota, em servicos.py

Origem: Book, Ficha 15. Formato: Contexto · Decisão · Alternativas · Consequências · Fundamentação (modelo ADR-000 do OS_OFB e AWS Prescriptive Guidance).

**Regra de negócio fora da rota, em `servicos.py`** · Status: Aceita · Data: 20/10/2026

- **Contexto:** se a regra mora na rota Flask, só dá para testar subindo servidor e banco, e a API teria de copiar a regra.
- **Decisão:** toda regra (validação, máquina de estados, quem pode o quê) fica em funções puras em `servicos.py`; as rotas só traduzem HTTP ↔ chamada.
- **Alternativas:** regra na rota (rápido de escrever, impossível testar isolado); regra no modelo SQLAlchemy (amarra regra ao banco).
- **Consequências:** (+) tela e API usam a mesma função `transicionar`; (+) testes rápidos. (−) uma camada a mais para quem está começando.
- **Fundamentação:** SOMMERVILLE (2018), 6.3.1, p. 156; MARTIN (2019).
