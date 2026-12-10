# ADR-002 — Máquina de estados explícita com perfis por transição

Origem: Book, Ficha 15. Formato: Contexto · Decisão · Alternativas · Consequências · Fundamentação (modelo ADR-000 do OS_OFB e AWS Prescriptive Guidance).

**Máquina de estados explícita com perfis por transição** · Status: Aceita · Data: 03/11/2026

- **Contexto:** no Carrex original qualquer estado ia para qualquer outro; ficha entregue podia voltar a pendente sem rastro (risco à H2).
- **Decisão:** dicionário `TRANSICOES[(de, para)] = perfis` + regras de domínio (coleta ≠ entrega, EM_ROTA exige rota, motorista só na própria rota); exceção `AcessoNegadoError` (403) separada de `RegraNegocioError` (409).
- **Alternativas:** campo livre de status com validação só na tela (contornável por requisição direta); biblioteca de state machine (dependência para 9 estados).
- **Consequências:** (+) a tela só mostra botões válidos (`acoes_disponiveis`); (+) histórico registra cada transição. (−) erro de digitação no admin exige cancelar e emitir de novo.
- **Fundamentação:** SOMMERVILLE (2018), 5.4.2; padrão do `servicos.transicionar` do OS_OFB.
