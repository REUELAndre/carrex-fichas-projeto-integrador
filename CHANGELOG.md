# Notas da versão

## v1.1 — CRUD completo e atividades do Ciclo 1

### Novo
- Editar e excluir ficha, na tela e na API (`POST /api/v1/fichas` → 201 + `Location`; `DELETE` → 204). Regra: só o admin, e só ficha PENDENTE. Ficha que já saiu → 409, deve ser cancelada.
- As atividades de agosto e setembro (Unidades 1 a 6) foram feitas à parte e são entregues no zip, fora deste repositório.

### Testes
- 90 no total, 21 novos em `test_crud.py`.

## v1.0: Incremento 3 (08/12/2026)

### Novo
- API `/api/v1` com quatro rotas: `GET /fichas` (com filtro `?status=`), `GET /fichas/{id}`, `PATCH /fichas/{id}/status` e `GET /resumo`.
- Tela `/painel`, que carrega os dados só pela API (com `fetch`) e tem ação rápida para marcar ENTREGUE ou COLETADO.
- `Dockerfile` e `docker-compose.yml`, com o banco num volume e o contêiner rodando sem usuário root.
- `seed_demo.py`, que cria dados fictícios para a demonstração, e `rodar.cmd`, que sobe o sistema no Windows.

### Corrigido
- O histórico gravava a hora em UTC. Agora grava a hora local do servidor.

### Testes
- 69 testes no total, 13 deles novos em `test_api.py`.

## inc2: Incremento 2 (24/11/2026)

### Novo
- Máquina de estados com permissão por perfil e regras do negócio: uma coleta não pode terminar como "entregue", e só sai para a rua (EM_ROTA) a ficha que já tem rota.
- Cadastro de rotas com motorista e ajudante, e vínculo de fichas a rotas.
- Histórico de mudanças de estado e baixa do frete.
- Cadastro de usuários com perfis (admin, motorista, ajudante e cliente). O usuário cliente vê só as fichas da própria empresa.

### Segurança (OWASP: antes × depois)
- Senhas guardadas com hash scrypt e sal. A senha `1234` e a `SECRET_KEY` fixa saíram do código.
- Token CSRF exigido em todo formulário e em todo PATCH.
- Cabeçalhos de segurança (CSP, nosniff, X-Frame-Options), cookie da sessão com HttpOnly e SameSite, e modo debug desligado por padrão.
- Login bloqueado após 5 tentativas erradas, mensagem de erro que não revela se o e-mail existe, e senha mínima de 10 caracteres com letras e números.

### Testes
- 56 testes no total.

## inc1: Incremento 1 (10/11/2026)
- Emissão e listagem de fichas vinculadas a cliente, com numeração separada por direção e dados salvos no SQLite.
- Login e cadastro de clientes.
- 13 testes.
- Riscos conhecidos (corrigidos no inc2): `SECRET_KEY` fixa, admin com senha padrão e formulários sem CSRF.
