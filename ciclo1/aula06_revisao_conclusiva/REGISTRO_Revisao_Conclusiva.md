# Aula 6 — Revisão Conclusiva do Ciclo 1 e abertura do projeto

Fonte: *Ciclo2_Revisao_Conclusiva_Desenvolvimento_de_Sistemas_CEUB_v6.3*, slide 25, “Suas atividades para as próximas aulas”.

| # | Atividade pedida | O que foi feito | Onde está |
|---|---|---|---|
| 01 | **Trabalho individual ou em equipe** (até 3 integrantes) | Projeto próprio, o Carrex Fichas, feito **individualmente**. Autor: Reuel Andre Amarro Santos (matrícula 56405607) | Book, índice |
| 02 | **Trazer três ideias** — problemas reais com usuário identificável | 1) Carrex Fichas (fichas de coleta e entrega) · 2) Ponto eletrônico · 3) Controle de frota | Book, Ficha 2 |
| 03 | **Reler as obras** — escolher um dos sete temas e localizar o capítulo | Tema escolhido: **arquitetura em camadas e decisões registradas**. Capítulo: SOMMERVILLE (2018), 6.3.1, p. 156, mais MARTIN (2019). Aplicado no ADR-001. | Book, Fichas 7 e 15 |
| 04 | **Criar o repositório** — README inicial e primeiro commit publicado | Repositório `Projeto_Integrador_Carrex` com README e histórico de commits. Publicado em https://github.com/REUELAndre/carrex-fichas-projeto-integrador. | `git log` |

## Jornada do Ciclo 1 (slide 4), aplicada ao Carrex

| Etapa | Aula | O que a turma construiu | Equivalente no Carrex | Pasta |
|---|---|---|---|---|
| 1 | Aula 1 | Página HTML de identificação, DevTools, 1º commit | Página de apresentação | `aula01_u1_pagina_inicial/` |
| 2 | Aula 2 | Protocolos: DNS, TCP/IP, HTTP, REST | Relatório de requisições, mini-cliente, 4 laboratórios | `aula02_u2_protocolos/` |
| 3–4 | Aula 3 | HTML + CSS + JS → Conecta Bairro em 8 sprints | Vitrine de serviços Carrex em 8 sprints | `aula03_u3_frontend/` |
| 5 | Aula 4 | Conecta Bairro_SIC: 4 ataques e defesas | Laboratório executado + matriz no Carrex | `aula04_u6_seguranca/` |
| 6 | Aula 5 | OS_OFB: Flask, SQLAlchemy, REST, camadas, testes | Carrex Fichas full stack com CRUD | `aula05_u4u5_fullstack/` + `mvp/` |

## Pergunta da revisão (slide 14)

> *“Seu código de front-end de agosto ainda é legível por você hoje — e por quem nunca o viu?”*

Sim, por três motivos:
- o `app.js` da vitrine tem uma função por responsabilidade (`cartao`, `render`, `carregar`);
- não usa `innerHTML` com dados;
- os comentários apontam a que sprint cada trecho pertence.

O mesmo padrão foi levado para o `painel.js` do Carrex Fichas.
