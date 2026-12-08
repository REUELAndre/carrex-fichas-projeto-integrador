# Ficha 12 — Roteiro de incrementos e Definição de Pronto

Referências: COHN (2011), cap. 13–14; PRESSMAN & MAXIM (2021), cap. 4 (4.4–4.6, go/no-go); SOMMERVILLE (2018), 2.3.2 (entrega incremental), p. 48.

| Incremento | Quando | Entrega | Hipóteses | Critério de aceitação | Go/no-go |
|---|---|---|---|---|---|
| **1** | Aula 14 · 10/11 (EP2) | Emitir e listar fichas vinculadas a cliente, com estado e número por direção persistidos no SQLite; login | H1 | Ficha emitida aparece na lista como PENDENTE; reinicia a aplicação e ela continua lá | **Go** se H1 confirmada por ao menos 2 de 3 tentativas cronometradas |
| **2** | Aula 16 · 24/11 (EP3) | Máquina de estados, rotas, histórico, baixa do frete, acesso por papel e correções OWASP | H2, H3 | Transição inválida recusada; motorista de outra rota → 403; cliente só vê as suas | **Go** se nenhuma transição indevida passar nos testes |
| **3** | Aula 18 · 08/12 (EP4) | `GET/PATCH /api/v1/fichas`, `GET /api/v1/resumo`, painel consumindo a API, Docker, release `v1.0` | H4 | Painel funciona só via API; outra pessoa sobe o sistema só com o Book | **Go para Demo Day** se a reprodução por outra pessoa tiver sucesso |

## Máquina de estados alvo

`PENDENTE → EM_ROTA → ENTREGUE | COLETADO` · `EM_ROTA → TENTATIVA | PROBLEMA → EM_ROTA | NA_BASE → RETIRADO_NA_BASE` · qualquer estado não final → `CANCELADO` (só admin). Detalhe na Ficha 14.

## Definição de Pronto (DoD)

1. Critérios de aceitação da história atendidos e demonstráveis.
2. Regra de negócio fora da rota (`servicos.py`) e coberta por teste pytest verde.
3. `python -m pytest -q` verde na máquina do autor **e** num clone limpo do repositório (outra pasta ou outro computador).
4. Dado persiste após reiniciar a aplicação.
5. Nenhum segredo, senha ou dado real no código (senhas e chaves só por variável de ambiente).
6. Commit com mensagem legível; README/CHANGELOG atualizados; tag do incremento criada.
7. Ficha correspondente do Book atualizada com a evidência (print, hash de commit ou saída de teste).
8. Outra pessoa consegue executar seguindo apenas o Book.
