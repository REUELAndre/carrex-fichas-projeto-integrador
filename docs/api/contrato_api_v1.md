# Contrato da API v1 — Carrex Fichas

Versão legível do contrato. A especificação formal (OpenAPI 3) está em [`openapi.yaml`](openapi.yaml), que pode ser aberta em https://editor.swagger.io. Decisão registrada no [ADR-005](../adr/ADR-005-api-rest-versionada.md).

- **Base:** `http://127.0.0.1:5000/api/v1`
- **Autenticação:** sessão do login (cookie). Sem login, qualquer rota responde **401**.
- **Proteção CSRF:** `POST`, `PATCH` e `DELETE` exigem o cabeçalho `X-CSRF-Token`; sem ele a resposta é **403**.
- **Formato:** JSON. Os erros vêm como `{"erro": "mensagem"}`.
- **Privacidade:** a ficha não devolve o telefone do destinatário nem o documento do cliente.

| Método | Rota | Quem pode | Sucesso | Erros |
|---|---|---|---|---|
| GET | `/fichas[?status=EM_ROTA]` | admin (todas), motorista/ajudante (própria rota), cliente (próprias fichas) | 200 lista | 400 status inválido · 401 |
| POST | `/fichas` | admin | **201** + `Location: /api/v1/fichas/{id}` | 400 dado inválido · 401 · 403 |
| GET | `/fichas/{id}` | quem pode ver a ficha | 200 | 401 · 403 · 404 |
| PATCH | `/fichas/{id}/status` corpo `{"status": "ENTREGUE"}` | conforme a máquina de estados (Ficha 14) | 200 | 400 · 401 · 403 perfil · 404 · **409** transição não permitida |
| DELETE | `/fichas/{id}` | admin, só ficha PENDENTE | **204** | 401 · 403 · 404 · **409** ficha já saiu (cancelar) |
| GET | `/resumo` | qualquer perfil logado (sobre as fichas que vê) | 200 `{total, por_estado, frete_a_receber}` | 401 |

## Exemplo — criar ficha

```http
POST /api/v1/fichas
Content-Type: application/json
X-CSRF-Token: <token>

{"tipo": "ENTREGA", "direcao": "GYN_BSB", "cliente_id": 1, "destinatario": "Mercado Sol", "valor_frete": 70}
```

```http
HTTP/1.1 201 Created
Location: /api/v1/fichas/6

{"id": 6, "numero": 4, "tipo": "ENTREGA", "direcao": "GYN_BSB", "status": "PENDENTE", "cliente": "Comercial Alfa Ltda",
 "destinatario": "Mercado Sol", "cidade": null, "rota": null, "valor_frete": 70.0, "frete_pago": false, ...}
```

## Exemplo — transição recusada

```http
PATCH /api/v1/fichas/1/status        {"status": "EM_ROTA"}     (a ficha 1 já está ENTREGUE)
HTTP/1.1 409 Conflict                {"erro": "Transição ENTREGUE -> EM_ROTA não permitida."}
```

## Provas

| Comportamento | Teste |
|---|---|
| 401 sem login, em JSON | `test_api.py::test_anonimo_recebe_401_em_json` |
| Filtro por status e 400 para status inválido | `test_api.py::test_filtro_por_status` |
| JSON sem telefone | `test_api.py::test_json_nao_vaza_telefone` |
| 403 para motorista de outra rota | `test_api.py::test_motorista_ve_so_a_propria_rota` |
| 409 para transição inválida | `test_api.py::test_transicao_invalida_da_409` |
| 403 sem token CSRF | `test_api.py::test_patch_sem_csrf_e_barrado`, `test_crud.py::test_api_delete_sem_csrf_barrado` |
| 201 + Location e 400 na criação | `test_crud.py::test_api_cria_com_201_e_location`, `::test_api_criacao_invalida_400` |
| 204 para pendente e 409 para ficha em rota | `test_crud.py::test_api_exclui_pendente_204_e_em_rota_409` |
