# Ficha 19 — Guia de reprodução (do zero ao MVP rodando)

Referência: SOMMERVILLE (2018), 7.3.2 (gerenciamento de configuração). Testado no Windows 11 com PowerShell e Python 3.12.

## Caminho rápido — um clique

Windows: dois cliques em `executar.bat` (na raiz do projeto). Linux/macOS: `bash executar.sh`.
O script faz os passos do Caminho A sozinho: cria o venv, instala, roda os testes, cria os dados de demonstração e abre `http://127.0.0.1:5000` (admin `admin@carrex.local` / `Professor2026`).

## Caminho A — Python + venv (recomendado para a aula)

| Nº | Etapa | Comando PowerShell | Resultado esperado |
|---|---|---|---|
| 1 | Entrar no projeto | `cd Projeto_Integrador_Carrex\mvp` | — |
| 2 | Verificar Python | `python --version` | 3.10 ou mais novo |
| 3 | Criar ambiente virtual | `python -m venv .venv` | pasta `.venv` |
| 4 | Permitir scripts (se necessário) | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` | — |
| 5 | Ativar | `.\.venv\Scripts\Activate.ps1` | prompt com `(.venv)` |
| 6 | Dependências | `python -m pip install -r requirements.txt` | Flask, Flask-SQLAlchemy, pytest |
| 7 | Testes | `python -m pytest -q` | **`90 passed`** |
| 8 | Definir a senha do admin | `$env:CARREX_ADMIN_SENHA = "MinhaSenha2026"` | — |
| 9 | Entrar na aplicação | `cd src` | — |
| 10 | (Opcional) Dados de demonstração | `python seed_demo.py` | “Demo criada…” |
| 11 | Subir | `python app.py` | `Running on http://127.0.0.1:5000` |
| 12 | Usar | abrir `http://127.0.0.1:5000` e entrar com `admin@carrex.local` | lista de fichas |
| 13 | Persistência | `Ctrl+C`, `python app.py` de novo | os dados continuam (`src/instance/carrex.db`) |

Atalho no Windows: depois dos passos 3 e 6, `rodar.cmd` sobe a aplicação.

> Se você não definir `CARREX_ADMIN_SENHA` antes da **primeira** execução, o sistema gera uma senha aleatória e a mostra uma vez no terminal. Isso é proposital (OWASP A07).

## Caminho B — Docker Compose

```powershell
cd Projeto_Integrador_Carrex\mvp
Copy-Item .env.example .env
notepad .env
docker compose up -d --build
docker compose logs -f app
```

No `.env`, troque `CARREX_ADMIN_SENHA` e gere `CARREX_SECRET_KEY` com `python -c "import secrets; print(secrets.token_hex(32))"`. Depois abra `http://localhost:5000`. O banco fica no volume `dados` e sobrevive a `docker compose down` / `up`.

Para criar os dados de demonstração dentro do contêiner:

```powershell
docker compose exec app python seed_demo.py
```

## Roteiro de demonstração ponta a ponta (com `seed_demo.py`)

Todos os usuários de demonstração usam a senha `Demo2026Carrex`.

1. Entrar como **admin** → `Fichas`: 5 fichas em estados diferentes; filtrar por `EM_ROTA`.
2. Abrir a ficha **3 (Depósito Norte, PENDENTE)** → vincular à rota “GYN → BSB manhã” → clicar `EM_ROTA`.
3. **Sair** e entrar como **joao@carrex.local** (motorista) → ele vê só as fichas da própria rota.
4. Abrir a ficha 3 → só aparecem COLETADO, TENTATIVA e PROBLEMA → clicar **COLETADO**.
5. Tentar abrir `/clientes` → **403**.
6. Voltar como admin → ficha 3 → histórico mostra João → **Dar baixa no frete**.
7. Tentar mudar a ficha 3 de novo → não há botões: o estado é final.
8. Abrir **Painel** → totais e “ações rápidas” carregados pela API.
9. Parar e subir a aplicação → tudo continua lá.

Chamada direta à API, logado (DevTools → Console):

```js
fetch('/api/v1/fichas?status=EM_ROTA').then(r => r.json()).then(console.table)
```

## Problemas conhecidos

| Sintoma | Causa | Solução |
|---|---|---|
| `Activate.ps1 não pode ser carregado` | política de execução | passo 4 |
| `ModuleNotFoundError: flask` | venv não ativado | passo 5 |
| Não sei a senha do admin | `CARREX_ADMIN_SENHA` não definida na 1ª execução | ver a senha gerada no terminal, ou apagar `src/instance/carrex.db` e subir de novo com a variável |
| Fui deslogado ao reiniciar | sem `CARREX_SECRET_KEY`, a chave muda a cada execução | definir `CARREX_SECRET_KEY` |
| `429 Muitas tentativas` | 5 senhas erradas | aguardar 5 minutos |
