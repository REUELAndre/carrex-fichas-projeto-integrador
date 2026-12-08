# Ficha 11 — Canvas de hipóteses

Formato: GOTHELF & SEIDEN (2022), cap. 4 (Canvas do Lean UX). Prioridade = Risco (Alto 3, Médio 2, Baixo 1) × Incerteza (1–3). Testamos primeiro o que, se estiver errado, derruba o projeto.

| # | Acreditamos que… | Usuário | Saberemos quando… (sinal) | Como testar | Risco | Inc. | Prior. | Incr. |
|---|---|---|---|---|---|---|---|---|
| H1 | ter o estado de cada ficha num único lugar elimina a consulta a planilha/WhatsApp | Administrativo (admin) | o administrativo responde “em que etapa está a ficha Nº X?” só pela lista, em **até 1 minuto**, em pelo menos 2 de 3 tentativas | Teste cronometrado com 3 perguntas (Ficha 18) | Alto (3) | 3 | **9** | 1 |
| H2 | travar a máquina de estados (sem pular etapa, sem reabrir ficha concluída, coleta não vira “entregue”) evita frete perdido | Administrativo | **nenhuma** transição inválida é aceita nos testes | `test_servicos.py` (máquina de estados) | Alto (3) | 2 | **6** | 2 |
| H3 | separar perfis (admin × motorista/ajudante × cliente) evita ações indevidas | Admin, equipe de campo, cliente | nenhum motorista vê/altera ficha de outra rota nem cancela; cliente só vê as próprias fichas e não altera nada | `test_seguranca.py` (403) | Médio (2) | 2 | **4** | 2 |
| H4 | expor as fichas em `/api/v1` permite painéis sem duplicar regra nem tocar no banco | Gestão / dono | o painel funciona só com `fetch` na API e a regra continua apenas em `servicos.py` | `test_api.py` + tela `/painel` | Baixo (1) | 1 | **1** | 3 |

**Ordem de ataque:** H1 → H2 → H3 → H4.
