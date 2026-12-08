# Ficha 20 — Retrospectiva e pitch final

## Retrospectiva (manter · melhorar · parar · começar)

| | |
|---|---|
| **Manter** | Partir de um problema real com usuário acessível; regra pura em `servicos.py` testada antes da tela; um commit e uma tag por incremento |
| **Melhorar** | Validar com usuário **antes** de cada incremento, não só no fim (Ficha 18) |
| **Parar** | Começar incremento com segredo e senha no código “para corrigir depois” — o Incremento 1 fez isso e custou um incremento inteiro de correções |
| **Começar** | Medir o tempo de resposta do administrativo como métrica contínua; publicar o repositório desde o primeiro commit |

## Decisões e autores (para a arguição individual)

| Decisão | Onde | Autor que sustenta |
|---|---|---|
| Três incrementos com go/no-go | Fichas 12 e 16 | PRESSMAN & MAXIM (2021), cap. 4 · SOMMERVILLE (2018), 2.3.2 |
| Histórias, critérios e DoD | Ficha 13 | COHN (2011), cap. 13–14 |
| Hipóteses priorizadas por risco | Ficha 11 | GOTHELF & SEIDEN (2022), cap. 4 |
| Máquina de estados | Ficha 14, ADR-002 | SOMMERVILLE (2018), 5.4.2 |
| Camadas, regra fora da rota | Ficha 15, ADR-001 | SOMMERVILLE (2018), 6.3.1 · MARTIN (2019) |
| Refazer em Flask (MVP mínimo) | ADR-003 | GOTHELF & SEIDEN (2022), cap. 6 |
| API REST versionada | ADR-005 | FERREIRA (2021) |
| Correções antes/depois | Ficha 17 | OWASP Top 10 (2021) |
| Guia de reprodução | Ficha 19 | SOMMERVILLE (2018), 7.3.2 |

## Backlog pós-v1.0

| ID | Item |
|---|---|
| H-13 | Usuário trocar a própria senha e admin desativar usuário pela tela |
| H-14 | Token de API para integrações de terceiros (hoje só sessão) |
| H-15 | Cobrança por PIX (existia no Carrex Java) |
| H-16 | Migrações de esquema versionadas (Flask-Migrate) antes de mudar o modelo em produção |

## Pitch v3 (≈ 90 s)

> **Problema.** Numa transportadora pequena entre Goiânia e Brasília, cada coleta e entrega vira uma ficha de papel. O estado dela vive em fotos de WhatsApp e numa planilha, e o frete esquecido vira “fiado”.
>
> **Hipótese.** Se o estado de cada ficha estiver num só lugar, o administrativo responde “onde está a ficha X?” em menos de um minuto. E se só o motorista daquela rota puder marcar a entrega, acabam os erros e as fraudes.
>
> **O que construímos.** O Carrex Fichas, em Flask, em três incrementos: (1) emitir e listar fichas com persistência; (2) a máquina de estados — ficha entregue não volta, coleta não vira entrega —, o acesso por papel e as correções de segurança; (3) a API `/api/v1` e um painel que só conversa com ela.
>
> **Evidência.** 90 testes pytest verdes. Dez correções OWASP com antes e depois no próprio histórico do Git, incluindo a senha `1234` do primeiro incremento.
>
> **Reprodução.** Com o Book, qualquer colega sobe o sistema com `pip install`, `pytest` e `python app.py`, ou com `docker compose up`.
