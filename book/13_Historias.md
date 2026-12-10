# Ficha 13 — Histórias e critérios de aceitação

Formato: COHN (2011), cap. 13 (backlog do produto); critérios Dado/Quando/Então; estimativa em pontos (Fibonacci). Cada história é rastreada até o incremento e o teste que a prova.

**Classe (E/I/D/F, como na Ficha 6):** **E** = Essencial (sem ela não há produto) · **I** = Importante · **D** = Desejável · **F** = Futuro. Os itens D e F da Ficha 6 (cobrança PIX, IA, ponto, frota) ficaram fora do MVP e estão no backlog da Ficha 20. O andamento de cada história está no quadro de tarefas: [`docs/quadro_de_tarefas.md`](../docs/quadro_de_tarefas.md).

| ID | Classe | História | Pts | Incr. | Hip. | Teste que prova |
|---|---|---|---|---|---|---|
| H-01 | **E** | Como **administrativo**, quero emitir uma ficha de coleta/entrega com cliente e valor de frete, para não depender do papel. | 5 | 1 | H1 | `test_fluxo::test_emitir_e_listar_ficha`, `test_servicos::test_ficha_invalida` |
| H-02 | **E** | Como **administrativo**, quero ver a lista de fichas com o estado de cada uma, filtrando por estado, para responder ao cliente em menos de 1 minuto. | 3 | 1 | H1 | `test_fluxo::test_emitir_e_listar_ficha` |
| H-03 | **E** | Como **usuário**, quero entrar com e-mail e senha, para que só o pessoal da transportadora acesse. | 3 | 1 | H3 | `test_fluxo::test_sem_login_vai_para_tela_de_login` |
| H-04 | **I** | Como **administrativo**, quero montar a rota do dia (motorista + ajudante) e vincular fichas, para saber quem leva o quê. | 3 | 2 | H1 | `test_fluxo::test_fluxo_completo_com_rota_e_baixa` |
| H-05 | **E** | Como **motorista/ajudante**, quero marcar ENTREGUE/COLETADO/TENTATIVA/PROBLEMA nas fichas da minha rota, para o escritório saber na hora. | 5 | 2 | H1, H3 | `test_seguranca::test_ajudante_da_rota_registra_entrega` |
| H-06 | **E** | Como **administrativo**, quero que ficha concluída não reabra e que coleta não termine como “entregue”, para não perder frete. | 3 | 2 | H2 | `test_servicos::test_estado_final_nao_reabre`, `::test_coleta_nao_termina_como_entregue` |
| H-07 | **E** | Como **dono**, quero que motorista não veja nem altere ficha de outra rota e não cancele ficha. | 3 | 2 | H3 | `test_seguranca::test_motorista_de_outra_rota_nao_altera`, `::test_motorista_nao_cancela` |
| H-08 | **E** | Como **cliente**, quero acompanhar só as minhas fichas, sem ver dados de outros. | 2 | 2 | H3 | `test_seguranca::test_cliente_ve_so_as_suas_e_sem_telefone` |
| H-09 | **I** | Como **administrativo**, quero ver o histórico (quem mudou, de quê para quê, quando) e dar baixa no frete de ficha concluída. | 3 | 2 | H2 | `test_fluxo::test_fluxo_completo_com_rota_e_baixa`, `test_servicos::test_baixa_so_em_ficha_concluida_e_por_admin` |
| H-10 | **E** | Como **responsável pela segurança**, quero senhas com hash, sem senha padrão, com CSRF e limite de tentativas. | 5 | 2 | — | `test_seguranca.py` (A01–A07) |
| H-11 | **I** | Como **gestor**, quero consultar e atualizar fichas em JSON (`/api/v1`) e ter um painel com totais, sem acessar o banco. | 5 | 3 | H4 | `test_api.py` |
| H-13 | **I** | Como **administrativo**, quero corrigir ou excluir uma ficha emitida errada enquanto ela ainda não saiu (PENDENTE); depois disso, só cancelar. | 3 | 1.1 | H2 | `test_crud.py` (21 testes) |
| H-12 | **I** | Como **pessoa que assume o projeto**, quero subir o sistema do zero seguindo um guia (venv ou Docker). | 3 | 3 | — | Ficha 19 executada por outra pessoa |

## Critérios de aceitação detalhados (exemplos)

**H-05 — motorista registra resultado**
- *Dado* uma ficha de ENTREGA `EM_ROTA` na rota do motorista M, *quando* M clica em ENTREGUE (ou envia `PATCH /api/v1/fichas/{id}/status {"status":"ENTREGUE"}`), *então* o estado passa a ENTREGUE, `finalizado_em` é gravado e o histórico registra M.
- *Dado* a mesma ficha, *quando* outro motorista tenta o mesmo, *então* recebe **403** e nada muda.

**H-06 — ficha concluída não reabre**
- *Dado* uma ficha `ENTREGUE`, *quando* qualquer perfil pede `EM_ROTA`, *então* a tela mostra “Transição ENTREGUE -> EM_ROTA não permitida.” e a API responde **409**.

**H-08 — cliente vê só as suas**
- *Dado* um usuário-cliente da “Comercial Alfa”, *quando* abre `/fichas`, *então* vê apenas fichas da Alfa, sem o telefone do destinatário; ficha de outro cliente → **403**.

**H-11 — API**
- *Dado* um visitante sem login, *quando* chama `/api/v1/fichas`, *então* recebe **401** em JSON.
- *Dado* um admin, *quando* chama `GET /api/v1/fichas?status=PENDENTE`, *então* recebe só fichas pendentes, sem `destinatario_telefone`.
- `PATCH` sem o cabeçalho `X-CSRF-Token` → **403**.

**Velocidade:** Incr. 1 = 11 pts · Incr. 2 = 24 pts · Incr. 3 = 8 pts.
