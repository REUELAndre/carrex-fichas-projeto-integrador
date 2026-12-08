# Ficha 17 — Plano e evidências de teste

Referências: SOMMERVILLE (2018), 8.2 (desenvolvimento dirigido a testes), p. 218; PRESSMAN & MAXIM (2021), cap. 19 (19.1.4, critérios de pronto); OWASP Top 10 (2021).

## Como rodar

```powershell
cd Projeto_Integrador_Carrex\mvp
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Resultado da release: **90 passed** (`evidencias/pytest_v1.1.txt`).

## Plano (pirâmide)

| Arquivo | Nível | Testes | O que prova |
|---|---|---|---|
| `test_servicos.py` | Unidade (sem Flask, sem banco) | 31 | Validação da ficha, numeração, máquina de estados, perfis, baixa, senha forte |
| `test_fluxo.py` | Ponta a ponta (cliente HTTP + SQLite) | 6 | Login → cliente → ficha → rota → entrega → baixa; persistência após reiniciar |
| `test_seguranca.py` | Regressão de segurança | 19 | Um teste por achado OWASP (tabela abaixo) |
| `test_api.py` | API v1 | 13 | JSON, 401/403/404/409, CSRF no PATCH, filtro, resumo do painel |
| `test_crud.py` | CRUD (Unidade 5) | 21 | Editar e excluir só ficha PENDENTE e só admin; API 201 + Location, 204, 400, 403, 409 |

## Casos principais

| Caso | Entrada | Esperado | Teste |
|---|---|---|---|
| Fluxo feliz | PENDENTE→EM_ROTA→ENTREGUE | aceito | `test_servicos::test_fluxo_feliz_entrega` |
| Pular etapa | PENDENTE→ENTREGUE | recusado | `::test_nao_pula_etapa` |
| Reabrir concluída | estado final → qualquer | recusado | `::test_estado_final_nao_reabre` (4 casos) |
| Coleta “entregue” | COLETA → ENTREGUE | recusado | `::test_coleta_nao_termina_como_entregue` |
| Sair sem rota | PENDENTE→EM_ROTA sem rota | recusado | `::test_em_rota_exige_rota` |
| Motorista cancela | EM_ROTA→CANCELADO | 403 | `test_seguranca::test_motorista_nao_cancela` |
| Outra rota | motorista 2 na ficha do motorista 1 | 403 | `::test_motorista_de_outra_rota_nao_altera` |
| Cliente | vê só as suas, sem telefone | ok / 403 | `::test_cliente_ve_so_as_suas_e_sem_telefone` |
| Persistência | reinicia a aplicação | dado continua | `test_fluxo::test_dado_persiste_apos_reiniciar` |
| API anônima | sem login | 401 JSON | `test_api::test_anonimo_recebe_401_em_json` |
| API transição inválida | ENTREGUE→EM_ROTA | 409 | `test_api::test_transicao_invalida_da_409` |

## Segurança — OWASP Top 10: antes (Incremento 1) × depois (Incremento 2)

O Incremento 1 partiu do esqueleto do OS_OFB e herdou fragilidades reais. Elas estão no histórico Git (`git show inc1:mvp/src/app.py`) e foram corrigidas no Incremento 2.

| OWASP 2021 | Antes (`inc1`) | Depois (`inc2`/`v1.0`) | Evidência (teste) |
|---|---|---|---|
| **A07** Falhas de autenticação | Admin criado com senha `1234` no código | Senha de `CARREX_ADMIN_SENHA` ou aleatória; nenhuma senha no código | `test_admin_inicial_nao_tem_senha_1234`, `test_admin_sem_variavel_recebe_senha_aleatoria` |
| **A07** Força bruta | Tentativas ilimitadas | 5 erros em 5 min → HTTP 429 | `test_login_bloqueia_apos_5_tentativas` |
| **A07** Enumeração de usuários | — | Mesma mensagem para e-mail inexistente e senha errada | `test_mensagem_de_login_nao_revela_se_email_existe` |
| **A07** Senha fraca | Qualquer senha | 10+ caracteres com letras e números | `test_senha_fraca_recusada`, `test_usuario_com_senha_fraca_nao_e_criado` |
| **A02** Falhas criptográficas | `SECRET_KEY="troque-em-producao"` no código | `CARREX_SECRET_KEY` ou chave aleatória de 64 hex; senha com scrypt + sal | `test_secret_key_nao_e_a_do_modelo`, `test_senha_guardada_com_hash_e_sal` |
| **A01/A08** CSRF | Formulários sem token | Token na sessão exigido em todo POST/PATCH | `test_post_sem_csrf_e_barrado`, `test_api::test_patch_sem_csrf_e_barrado` |
| **A01** Controle de acesso | Todo usuário logado fazia tudo | Perfis por rota e por transição; cliente isolado | `test_motorista_nao_abre_telas_de_admin`, `test_motorista_so_ve_fichas_da_propria_rota`, `test_cliente_ve_so_as_suas_e_sem_telefone` |
| **A03** Injeção SQL | (SQLAlchemy já parametrizava) | Mantido e testado | `test_sql_injection_no_login_nao_entra` |
| **A03** XSS | (Jinja já escapava) | Mantido; `painel.js` usa `textContent`, nunca `innerHTML` | `test_xss_e_escapado` |
| **A05** Configuração | Sem cabeçalhos; `debug=True` fixo | CSP `script-src 'self'`, nosniff, X-Frame-Options DENY, Referrer/Permissions-Policy; debug só com `CARREX_DEBUG=1`; cookie HttpOnly + SameSite; contêiner sem root | `test_cabecalhos_de_seguranca`, `test_cookie_de_sessao_httponly`, `test_painel_carrega_sem_script_inline` |
| **A04** Design inseguro | Estado livre | Máquina de estados com estados finais | `test_reabrir_ficha_entregue_e_recusado` |
| Privacidade (LGPD) | — | API e perfil cliente sem telefone do destinatário | `test_api::test_json_nao_vaza_telefone` |
