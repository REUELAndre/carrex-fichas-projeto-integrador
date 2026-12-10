# Book do Projeto Integrador — Carrex Fichas

**Disciplina:** Desenvolvimento de Sistemas · Engenharia de Computação · CEUB · 2026/2 · Prof. Uender Amaral
**Caminho escolhido:** B — Projeto próprio (problema real, usuário identificável), com o OS_OFB_CEUB_FS como referência de profundidade
**Formato:** trabalho individual · **Autor:** Reuel Andre Amarro Santos · matrícula 56405607
**Repositório:** https://github.com/REUELAndre/carrex-fichas-projeto-integrador · tags `inc1`, `inc2`, `v1.0`, `v1.1`
**Stack:** Python 3.12 · Flask 3 · Flask-SQLAlchemy · SQLite · pytest · Docker Compose (a mesma do OS_OFB)

> Princípio do Ciclo 2: *quem lê o caderno, constrói o MVP.* Este Book, junto com o
> [README](../README.md), deve permitir que outra pessoa suba o sistema do zero.

## Controle das fichas

O mesmo controle está no Kit de Artefatos da disciplina, preenchido em [`docs/Kit_Artefatos_Carrex.xlsx`](../docs/Kit_Artefatos_Carrex.xlsx).


| Ficha | Nome | Evidência | Arquivo | Status |
|---|---|---|---|---|
| 1–10 | Ciclo 1 (descoberta) | Cartões, matriz, pitch, escopo, ADR-001, proposta | [01_Ciclo1_Fichas_01_a_10.md](01_Ciclo1_Fichas_01_a_10.md) | Sim |
| 11 | Canvas de hipóteses | Hipóteses priorizadas | [11_Hipoteses.md](11_Hipoteses.md) | Sim |
| 12 | Roteiro de incrementos e DoD | 3 incrementos + DoD | [12_Incrementos_DoD.md](12_Incrementos_DoD.md) | Sim |
| 13 | Histórias e critérios de aceitação | Backlog estimado | [13_Historias.md](13_Historias.md) | Sim |
| 14 | Modelo de dados e máquina de estados | Diagramas | [14_Modelo_Estados.md](14_Modelo_Estados.md) | Sim |
| 15 | Arquitetura e ADRs | Camadas + ADR-001…005 | [15_Arquitetura_ADRs.md](15_Arquitetura_ADRs.md) | Sim |
| 16 | Registro de incremento | Planejado × entregue, go/no-go | [16_Registro_Incrementos.md](16_Registro_Incrementos.md) | Sim |
| 17 | Plano e evidências de teste | Suíte pytest verde + OWASP antes/depois | [17_Testes.md](17_Testes.md) | Sim |
| 18 | Relatório de validação com o usuário | Roteiro, achados, decisões | [18_Validacao.md](18_Validacao.md) | Roteiro pronto; **sessões a realizar pelo autor** |
| 19 | Guia de reprodução | Do zero ao MVP | [19_Guia_Reproducao.md](19_Guia_Reproducao.md) | Sim |
| 20 | Retrospectiva e pitch final | Lições + pitch v3 | [20_Retrospectiva_Pitch.md](20_Retrospectiva_Pitch.md) | Sim (revisar após o Demo Day) |

## Mapa rubrica → evidência

| # | Critério (pts) | Onde está |
|---|---|---|
| 1 | Problema e hipóteses (4) | Fichas 1–5, 8, 11 |
| 2 | Backlog, histórias e critérios (4) | Fichas 6, 13 (histórias com classe E/I/D/F) · [quadro de tarefas](../docs/quadro_de_tarefas.md) |
| 3 | Modelo, arquitetura e ADRs (4) | Fichas 7, 14, 15 · [`docs/`](../docs/README.md): ADRs, diagramas e [contrato da API](../docs/api/contrato_api_v1.md) |
| 4 | Incrementos e testes (4) | Fichas 12, 16, 17 |
| 5 | Validação com o usuário (4) | Ficha 18 |
| 6 | Reprodutibilidade (4) | Ficha 19 + README |
| 7 | Fluxo ponta a ponta (6) | Telas + `/api/v1` + SQLite persistente ([prints](../evidencias/prints/)) |
| 8 | Testes e segurança (4) | `python -m pytest -q` → **90 passed** + [Ficha 17 §OWASP](17_Testes.md) |
| 9 | Versionamento e release (2) | https://github.com/REUELAndre/carrex-fichas-projeto-integrador · `git log`, tags `inc1`/`inc2`/`v1.0`/`v1.1`, [CHANGELOG](../CHANGELOG.md) |
| 10 | Demonstração e defesa (4) | Ficha 20 + [roteiro de apresentação](../../Roteiro_Apresentacao/) |

## Itens que dependem do autor (não inventados)

- Ficha 18: as sessões de validação com motoristas e administrativo precisam ser feitas de verdade.
