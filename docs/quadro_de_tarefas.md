# Quadro de tarefas — Carrex Fichas

Quadro do backlog (critério 2 da rubrica: "quadro de tarefas ou similar"). As histórias vêm da Ficha 13; a classe E/I/D/F, da Ficha 6. Cada cartão aponta para o incremento, a versão no Git e o teste que o prova.

Legenda: **E** Essencial · **I** Importante · **D** Desejável · **F** Futuro · pts = estimativa (Fibonacci)

## ✅ Feito

| Cartão | Classe | Pts | Entregue em | Prova |
|---|---|---|---|---|
| H-01 Emitir ficha com cliente e frete | E | 5 | Incremento 1 · `inc1` | `test_fluxo::test_emitir_e_listar_ficha` |
| H-02 Listar fichas com estado e filtro | E | 3 | Incremento 1 · `inc1` | `test_fluxo::test_emitir_e_listar_ficha` |
| H-03 Login com e-mail e senha | E | 3 | Incremento 1 · `inc1` | `test_fluxo::test_sem_login_vai_para_tela_de_login` |
| H-04 Rota do dia (motorista + ajudante) | I | 3 | Incremento 2 · `inc2` | `test_fluxo::test_fluxo_completo_com_rota_e_baixa` |
| H-05 Motorista registra o resultado da entrega | E | 5 | Incremento 2 · `inc2` | `test_seguranca::test_ajudante_da_rota_registra_entrega` |
| H-06 Ficha concluída não reabre; coleta ≠ entrega | E | 3 | Incremento 2 · `inc2` | `test_servicos::test_estado_final_nao_reabre` |
| H-07 Motorista só na própria rota, sem cancelar | E | 3 | Incremento 2 · `inc2` | `test_seguranca::test_motorista_de_outra_rota_nao_altera` |
| H-08 Cliente vê só as próprias fichas | E | 2 | Incremento 2 · `inc2` | `test_seguranca::test_cliente_ve_so_as_suas_e_sem_telefone` |
| H-09 Histórico de estados e baixa do frete | I | 3 | Incremento 2 · `inc2` | `test_fluxo::test_fluxo_completo_com_rota_e_baixa` |
| H-10 Segurança: hash, sem senha padrão, CSRF, limite de login | E | 5 | Incremento 2 · `inc2` | `test_seguranca.py` (19 testes) |
| H-11 API `/api/v1` e painel | I | 5 | Incremento 3 · `v1.0` | `test_api.py` (13 testes) |
| H-13 Editar e excluir ficha PENDENTE (CRUD) | I | 3 | `v1.1` | `test_crud.py` (21 testes) |
| Execução em um clique (`executar.bat`) e acesso do professor | I | 2 | `v1.2` | Clone limpo do GitHub executado: 90 testes passando, login do professor |
| Repositório publicado no GitHub, com tags e notas da versão | E | 1 | `v1.2` | https://github.com/REUELAndre/carrex-fichas-projeto-integrador |

## 🔄 A fazer (depende de pessoas de fora)

| Cartão | Classe | Por que ainda não está feito |
|---|---|---|
| H-12 Outra pessoa reproduz o sistema do zero só com o Book ("teste-relâmpago", Ficha 19) | I | Precisa de alguém de fora executar e registrar na tabela da Ficha 16 |
| Sessões de validação com administrativo e motorista (Ficha 18) | E | Roteiro e instrumento prontos; os resultados só podem ser registrados depois das sessões reais |

## 📋 Backlog futuro (fora do MVP)

| Cartão | Classe | Origem |
|---|---|---|
| Trocar a própria senha e desativar usuário pela tela | D | Ficha 20 (H-13 do backlog pós-v1.0) |
| Token de API para integrações de terceiros | D | Ficha 20 / ADR-005 |
| Cobrança por PIX | F | Ficha 6 e Ficha 20 |
| Migrações de esquema versionadas (Flask-Migrate) | D | Ficha 20 |
| Leitura de ficha por foto (IA), ponto eletrônico, frota | F | Ficha 6 |

## Velocidade

| Incremento | Pontos planejados | Pontos entregues |
|---|---|---|
| 1 | 11 | 11 |
| 2 | 24 | 24 |
| 3 | 8 | 5 (H-12 depende de outra pessoa) |
