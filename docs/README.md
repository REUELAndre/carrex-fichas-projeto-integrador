# docs/ — diagramas, ADRs, contrato da API e gestão do projeto

Pasta pedida no checklist de entrega do Projeto Integrador ("repositório único com código, pasta docs/ (diagramas e ADRs), README e histórico incremental"). O raciocínio completo de cada item está no Book (`../book/`); aqui ficam os artefatos separados, um por arquivo.

| Pasta / arquivo | Conteúdo | Ficha do Book |
|---|---|---|
| [`adr/`](adr/) | ADR-001 a ADR-005: contexto, decisão, alternativas, consequências e fundamentação | 7 e 15 |
| [`diagramas/camadas.md`](diagramas/camadas.md) | Diagrama de camadas (apresentação → orquestração → regra → persistência) | 15 |
| [`diagramas/modelo_de_dados.md`](diagramas/modelo_de_dados.md) | Modelo de dados (Cliente, Usuário, Rota, Ficha, Histórico) | 14 |
| [`diagramas/maquina_de_estados.md`](diagramas/maquina_de_estados.md) | Máquina de estados da ficha, com quem pode cada transição | 14 |
| [`api/contrato_api_v1.md`](api/contrato_api_v1.md) · [`api/openapi.yaml`](api/openapi.yaml) | Contrato da API REST `/api/v1` (OpenAPI 3), conferido com as rotas reais do código | 15 (ADR-005) |
| [`quadro_de_tarefas.md`](quadro_de_tarefas.md) | Quadro do backlog: feito, a fazer e futuro, com classe E/I/D/F e prova de cada cartão | 6 e 13 |
| [`Kit_Artefatos_Carrex.xlsx`](Kit_Artefatos_Carrex.xlsx) | Kit de Artefatos da disciplina preenchido: controle das Fichas 1–20, âncoras × decisões, Ficha 11 e Ficha 12 | 11, 12 e controle do Book |

Os diagramas usam Mermaid, que o GitHub desenha automaticamente ao abrir o arquivo.
