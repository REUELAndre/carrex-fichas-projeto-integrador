# Aula 4 · Unidade 6 — Segurança em Aplicações Web

A atividade foi feita em duas partes.

1. **Laboratório do professor** (pacote `Projeto_Conecta_Bairro_Laboratorio_Seguranca_CEUB_v4.zip`, distribuído pelo professor e não incluído aqui). Ele foi executado de ponta a ponta, com as 7 etapas: preparar, validar, executar, explorar, corrigir, testar e produção.
2. **O mesmo método aplicado ao Carrex Fichas:** ameaça → impacto → controle → prova. Cada linha da matriz aponta para uma evidência.

Referências: OWASP Top 10 (2021); Aula 4 — *Segurança em Aplicações Web*, CEUB.

## 1. Execução do laboratório

| Etapa | Comando | Resultado | Evidência |
|---|---|---|---|
| Validar | `python -m pytest -q` | **6 passed** | `evidencias/testes.txt` |
| Explorar e corrigir | `python lab.py tudo` | 5 demonstrações com ANTES e DEPOIS | `evidencias/demos.txt` |
| Cabeçalhos | `GET /servicos` | CSP `default-src 'self'; script-src 'self'`, `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy` | `evidencias/headers.txt` |

Trechos de `evidencias/demos.txt`:

```
SQL Injection na BUSCA   ANTES: ... WHERE nome LIKE '%' OR '1'='1%'   →  DEPOIS: ... WHERE nome LIKE ?  (parâmetro)
SQL Injection no LOGIN   usuario = admin' --   →  DEPOIS: HTTP 401 (bypass bloqueado)
CSRF                     POST /perfil SEM token → 403   ·   COM token válido → 200
```

## 2. Matriz: ataque, defesa e prova (checklist da Aula 4)

| Ataque | Onde poderia acontecer no Carrex | Controle no Carrex Fichas | Como provar | Evidência |
|---|---|---|---|---|
| **SQL Injection (busca)** | Filtro de fichas por estado | SQLAlchemy só monta consultas parametrizadas; o filtro aceita apenas valores da lista `ESTADOS` | `/fichas?status=' OR '1'='1` cai no filtro vazio | `test_api::test_filtro_por_status` (valor inválido → 400) |
| **SQL Injection (login)** | Tela de login | Consulta parametrizada + comparação de hash | `admin@carrex.local' OR '1'='1` não entra | `test_sql_injection_no_login_nao_entra` |
| **XSS** | Nome de cliente, destinatário, painel | Jinja escapa por padrão; `painel.js` usa `textContent`; CSP `script-src 'self'` sem script inline | `<script>` cadastrado aparece como texto | `test_xss_e_escapado`, `test_painel_carrega_sem_script_inline` |
| **CSRF** | Mudar o estado da ficha, dar baixa, criar usuário | Token na sessão exigido em todo POST/PATCH; cookie `SameSite=Lax` | POST sem token → 403 | `test_post_sem_csrf_e_barrado`, `test_api::test_patch_sem_csrf_e_barrado` |
| **Senha em texto / senha padrão** | Cadastro de usuários e admin inicial | scrypt com sal (mesma função do laboratório); sem senha `1234`; senha forte | O hash muda a cada cadastro; `1234` não entra | `test_senha_guardada_com_hash_e_sal`, `test_admin_inicial_nao_tem_senha_1234` |
| **Força bruta** | Login | Limitador: 5 erros em 5 minutos → 429 (mesma ideia do `RateLimiter` do laboratório) | A 6ª tentativa é bloqueada | `test_login_bloqueia_apos_5_tentativas` |
| **Cabeçalhos ausentes** | Todas as respostas | CSP, `nosniff`, `X-Frame-Options DENY`, Referrer-Policy e Permissions-Policy | Inspecionar a resposta | `test_cabecalhos_de_seguranca` |
| **Produção** | Execução real | `debug` desligado por padrão; `SECRET_KEY` por variável de ambiente; contêiner sem root | — | `mvp/Dockerfile`, `.env.example` |

Resultado da suíte de segurança do Carrex: `evidencias/carrex_test_seguranca.txt`, com **19 testes passando**.

## 3. Definição de Pronto da Aula 4

- [x] Ambiente: venv ativo e dependências instaladas
- [x] Testes: `6 passed` no laboratório e 19 de segurança no Carrex
- [x] SQLi na busca → `[]`
- [x] SQLi no login → 401
- [x] XSS → texto literal
- [x] CSRF → 403 sem token
- [x] Senha → hash com sal
- [x] Cabeçalhos: CSP e `nosniff` presentes
- [x] Evidências: pasta `evidencias/` preenchida
- [x] Matriz: todas as linhas com prova
