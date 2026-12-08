# Ficha 18 — Relatório de validação com o usuário

Referências: GOTHELF & SEIDEN (2022), cap. 6–8 (MVP e experimentos); SOMMERVILLE (2018), 8.4 (testes de usuário), p. 224.

> ⚠️ **Esta ficha precisa de sessões reais.** O roteiro e as tabelas estão prontos, mas os
> resultados não foram preenchidos: inventar respostas de usuário invalidaria o critério 5.

## Participantes previstos

| Papel | Perfil no sistema | Quantidade |
|---|---|---|
| Administrativo da transportadora | admin | 1–2 |
| Motorista | motorista | 1–2 |
| Ajudante | ajudante | 1 (opcional) |
| Cliente da transportadora | cliente | 1 (opcional) |

Preparação: `python seed_demo.py` cria dados fictícios (5 fichas, 2 rotas, equipe e cliente). Usuários e senha no README.

## Roteiro (15 min por pessoa)

1. **Contexto (2 min):** “Como você descobre hoje em que etapa está uma ficha?” — anotar sem mostrar o sistema.
2. **H1 — cronometrada (admin):** dar 3 números de ficha e perguntar “em que etapa está?”. Medir o tempo de cada resposta usando só a lista/filtro.
3. **H3 (motorista):** entrar como `joao@carrex.local`, abrir a ficha da própria rota e marcar ENTREGUE. Depois tentar abrir `/clientes`. Observar se entende o 403.
4. **H2 (admin):** tentar reabrir a ficha recém-entregue. Registrar a reação à mensagem “Transição … não permitida”.
5. **H4 (admin/gestor):** abrir `/painel` e perguntar se os números batem com o que ele esperaria.
6. **Fechamento (3 min):** “O que faria você voltar para a planilha?” e “O que falta para usar amanhã?”

## Registro (preencher)

| Participante | Tarefa | Tempo / resultado | Observação literal | Hipótese | Confirma? |
|---|---|---|---|---|---|
| | H1 – ficha 1 | | | H1 | |
| | H1 – ficha 2 | | | H1 | |
| | H1 – ficha 3 | | | H1 | |
| | H3 – entregar | | | H3 | |
| | H3 – abrir /clientes (deve dar 403) | | | H3 | |
| | H2 – reabrir (deve recusar) | | | H2 | |
| | H4 – painel | | | H4 | |

## Achados → mudanças no backlog

| Achado | Severidade | Mudança no backlog | Incremento |
|---|---|---|---|
| | | | |

## Decisão

Critério da Ficha 12: **Go** se H1 for confirmada (≤ 1 min) em pelo menos 2 de 3 tentativas. Resultado: _[preencher]_.
