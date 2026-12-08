# Fichas 1 a 10 — Ciclo 1: da ideia ao projeto

Fonte do modelo: *Caderno de Dinâmicas, Aula 7 — Da ideia ao projeto, v1.1*.

## Ficha 1 · Classificação rápida

| Frase | Classificação | Justificativa |
|---|---|---|
| Quero usar Flask. | Tecnologia | É meio, não dor. |
| Quero criar um sistema para a transportadora. | Tema | Não diz quem sofre nem o quê. |
| A transportadora não sabe, em tempo real, quais fichas de coleta/entrega já foram feitas nem quais fretes estão sem pagar. | **Problema** | Tem usuário, dor e consequência mensurável. |
| Um sistema que registra a ficha e o estado dela do papel até o pagamento. | Solução | Resposta ao problema. |
| Quero ler a ficha de papel com IA. | Tecnologia/Solução | Pode ser parte da solução, não é o problema. |

## Ficha 2 · Três ideias

| | Ideia 1 — **Carrex Fichas** | Ideia 2 — Ponto eletrônico | Ideia 3 — Controle de frota |
|---|---|---|---|
| Usuário | Administrativo, motoristas e ajudantes de uma transportadora pequena (rota Goiânia ⇄ Brasília) | Funcionários e dono | Dono / responsável pela frota |
| Problema | Fichas de coleta/entrega em papel; estado e cobrança controlados em planilha e WhatsApp | Folha de ponto manual | Manutenção e abastecimento anotados em caderno |
| Consequência | Frete esquecido sem cobrança (“fiado”), retrabalho, cliente sem resposta | Erros na folha | Custos invisíveis |
| Como é hoje | Papel + planilha + fotos no WhatsApp | Papel | Caderno |
| Solução imaginada | Sistema web com ficha, rota, estado e baixa do frete | App de registro com foto | Cadastro de veículos e gastos |
| Evidência | Fichas de papel reais e planilhas de conferência de pagamentos da transportadora | Conversa com o dono | Notas de manutenção |

## Ficha 3 · Entrevista cruzada — enunciado revisado

> **Para** o administrativo de uma transportadora pequena, **que** precisa saber o estado de cada ficha de coleta/entrega e quais fretes ainda não foram pagos, **o Carrex Fichas** é um sistema web **que** centraliza a ficha, a rota, o estado e a baixa do frete em um só lugar, **diferente de** papel + planilha + WhatsApp, **porque** cada mudança de estado fica registrada por quem a fez — e só quem pode, pode.

## Ficha 4 · Matriz de decisão (1 a 5; peso entre parênteses)

| Critério | Ideia 1 Fichas | Ideia 2 Ponto | Ideia 3 Frota |
|---|---|---|---|
| Dor real e frequente (×2) | 5 → 10 | 3 → 6 | 2 → 4 |
| Acesso ao usuário (×1) | 5 | 4 | 4 |
| Cabe em incrementos (×1) | 4 | 4 | 3 |
| Valor demonstrável no Demo Day (×1) | 5 | 3 | 2 |
| **Total** | **24** | 17 | 13 |

**Decisão:** Ideia 1. É a dor mais frequente (todo dia há fichas), o usuário é acessível e o fluxo ficha → estado → baixa evolui naturalmente em três incrementos — o mesmo formato do OS_OFB (ordem → recebimento → faturamento).

## Ficha 5 · Pitch v2 (semáforo aplicado)

> “Toda manhã o administrativo de uma transportadora recebe fotos de fichas de papel pelo WhatsApp e passa para uma planilha. No fim do mês ninguém sabe quais fretes ficaram sem pagar. O **Carrex Fichas** registra cada coleta e entrega, mostra em que etapa ela está e deixa o motorista marcar *entregue* da rua — e só ele, e só nas fichas da rota dele. Hipótese principal: com o estado num lugar só, o administrativo responde ‘onde está a ficha X?’ em menos de 1 minuto.”

Semáforo recebido: 🟢 problema claro · 🟡 “cobrança automática por PIX” é grande demais → virou só “dar baixa no frete” · 🔴 “ler foto com IA” depende de serviço pago → fora do MVP.

## Ficha 6 · Escopo mínimo (E · I · D · F)

| Item | Classe | Motivo |
|---|---|---|
| Emitir ficha (coleta/entrega) com cliente e frete | **E**ssencial | Sem isso não há produto |
| Estados da ficha e quem pode mudá-los | **E**ssencial | Hipóteses H1, H2, H3 |
| Login com perfis (admin, motorista, ajudante, cliente) | **E**ssencial | Segurança e H3 |
| Rotas (motorista + ajudante + fichas do dia) | **I**mportante | Liga a ficha a quem executa |
| Histórico de mudanças de estado | **I**mportante | Rastreabilidade (quem fez o quê) |
| Baixa do frete | **I**mportante | Fecha o ciclo financeiro mínimo |
| API `/api/v1` + painel | **I**mportante | H4 |
| Cobrança PIX automática, conciliação bancária | **D**esejável | Fora do MVP |
| Leitura de foto com IA, ponto eletrônico, frota | **F**uturo | Fora do MVP |

**Backlog da Iteração 1:** H-01, H-02, H-03 (ver Ficha 13).

## Ficha 7 · Leitura orientada e ADR-001

Leitura: SOMMERVILLE (2018), 6.3.1, *arquitetura em camadas*, p. 156; MARTIN (2019), *Arquitetura Limpa* (banco e web são detalhes).

**ADR-001 — Regra de negócio fora da rota, em `servicos.py`.** Ver [Ficha 15](15_Arquitetura_ADRs.md#adr-001).

## Ficha 8 · Proposta de uma página

- **Problema:** estado de fichas e fretes espalhado em papel, planilha e WhatsApp.
- **Usuários:** administrativo (admin), motoristas e ajudantes (campo) e clientes que querem acompanhar as próprias fichas.
- **Objetivo do MVP:** uma ficha percorre `PENDENTE → EM_ROTA → ENTREGUE/COLETADO` (ou tentativa, problema, base, cancelamento), com persistência, executada só por perfis autorizados, consultável por tela e por API, e com baixa do frete.
- **Fora do escopo:** cobrança PIX, conciliação, IA, ponto, frota.
- **Stack:** Python 3.12, Flask, Flask-SQLAlchemy, SQLite, pytest, Docker Compose — a stack de referência da disciplina (ADR-003).
- **Riscos:** dados pessoais de destinatários (mitigado com minimização na API e no perfil cliente); acesso indevido (mitigado com perfis e testes de autorização).

## Ficha 9 · Laboratório — repositório

Repositório Git criado em `Projeto_Integrador_Carrex/` com um commit por incremento e tags `inc1`, `inc2` e `v1.0` (ver `git log --oneline --decorate`). Publicado em https://github.com/REUELAndre/carrex-fichas-projeto-integrador.

## Ficha 10 · Checklist de entrega do Ciclo 1

- [x] Problema com usuário identificável
- [x] Matriz de decisão justificada
- [x] Pitch v2
- [x] Escopo E·I·D·F e backlog da Iteração 1
- [x] ADR-001
- [x] Repositório com README e primeiro commit
