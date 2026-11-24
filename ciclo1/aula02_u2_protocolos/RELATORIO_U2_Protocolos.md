# Aula 2 · Unidade 2 — Protocolos da Web (AV1)

Projeto de aplicação: **Carrex Fichas**. Ferramentas: PowerShell, `curl`, `nslookup`, `ping`, `tracert`, Python 3.12 (biblioteca padrão).
Leituras: FERREIRA (2021), *API e web services*; RAJABOV (2023), infraestrutura back-end/front-end; CEUBOOK.

Entregável da AV1 (slide 14 da aula):

| # | Entregável | Arquivo |
|---|---|---|
| 1 | Relatório de 5 requisições reais (método, status, cabeçalhos e tempo) | esta página, seção 1 · `evidencias/requisicoes_bruto.txt` |
| 2 | Mini-cliente de API (GET e POST, trata a resposta JSON) | `mini_cliente_api.py` · `evidencias/mini_cliente_saida.txt` |
| 3 | Simuladores testados (4 laboratórios) | `evidencias/lab1_dns.txt` … `lab4_api_rest.txt` |

> Privacidade: os endereços IP da rede local e o IP público da máquina foram substituídos por `[IP-OCULTO]` antes da publicação. Foram mantidos só os IPs públicos do gov.br.

---

## 1. Relatório de 5 requisições reais

Coleta feita com `medir_requisicoes.py` em 24/11/2026. As requisições 4 e 5 vão para o próprio Carrex Fichas, rodando em `127.0.0.1`.

| # | Método e URL | Status | Tempo | Cabeçalhos relevantes | Leitura |
|---|---|---|---|---|---|
| 1 | `GET https://httpbin.org/get` | **200 OK** | 442 ms | `Content-Type: application/json`, `X-Content-Type-Options: nosniff` | Ciclo completo: DNS → TCP → TLS → HTTP. O corpo devolve os cabeçalhos que enviamos. |
| 2 | `HEAD https://www.gov.br/` | **403 Forbidden** | 183 ms | `Strict-Transport-Security: max-age=31536000; includeSubDomains` | O servidor recusa clientes automatizados sem um navegador típico (proteção anti-robô). O HSTS obriga o navegador a usar sempre HTTPS. |
| 3 | `POST https://jsonplaceholder.typicode.com/posts` | **201 Created** | 219 ms | `Location: …/posts/101`, `Cache-Control: no-cache`, `Server: cloudflare` | É a resposta REST correta para criação: 201 e o cabeçalho `Location` com o endereço do novo recurso. Passa por CDN (Cloudflare). |
| 4 | `GET http://127.0.0.1:5077/fichas` (Carrex, sem login) | **302 Found** | 2 ms | `Location: /login`, `Content-Security-Policy`, `X-Frame-Options: DENY` | A tela protegida redireciona para o login. Os cabeçalhos de segurança aparecem até no redirecionamento. |
| 5 | `GET http://127.0.0.1:5077/api/v1/fichas` (Carrex, sem login) | **401 Unauthorized** | 1 ms | `Content-Type: application/json` | Uma API não redireciona: responde 401 em JSON, para o cliente programático tratar (ADR-005). |

**Conclusões**
- O tempo das requisições externas (180–440 ms) é dominado pela rede: DNS, aperto de mão TCP e negociação TLS. As locais levam 1–2 ms. Esse é o “o que acontece em 200 ms” da aula.
- Os códigos de status são o contrato: 2xx sucesso, 3xx redirecionamento, 4xx erro do cliente. O Carrex usa 401, 403, 404 e 409 de propósito (Book, ADR-005).

## 2. Mini-cliente de API

`mini_cliente_api.py` usa só `urllib` e `json` e faz três chamadas:
- `GET /users/1`;
- `POST /posts`, com um aviso de “Ficha 42 entregue”;
- `GET /users/99999`, para forçar um 404.

O tratamento de erros é separado:
- **HTTPError**: o servidor respondeu com erro (4xx/5xx).
- **URLError ou timeout**: sem rede ou falha de DNS.
- **JSONDecodeError**: a resposta não veio em JSON.

Saída real (trecho de `evidencias/mini_cliente_saida.txt`):

```
=== POST /posts
status: 201  ·  tempo: 216 ms  ·  content-type: application/json; charset=utf-8
→ recurso criado com id 101 (a API fictícia não grava de verdade)

=== GET /users/99999 (erro tratado)
status: 404  ·  tempo: 210 ms
{ "erro": "Not Found" }
```

## 3. Simuladores (4 laboratórios)

| Lab | Comando | Resultado observado | O que aprendemos |
|---|---|---|---|
| 1 · DNS | `nslookup gov.br` | `gov.br` → `161.148.164.31` e `2804:151:3:2:161:148:164:31`; “Não é resposta autoritativa” | O DNS local responde do cache. O nome tem endereço IPv4 e IPv6. |
| 2 · TCP/IP | `ping -n 4 gov.br` · `tracert -d -h 12 gov.br` · `Test-NetConnection gov.br -Port 443` | O ping teve 100% de perda. O tracert passou por 6 saltos e depois só deu `*`. Mesmo assim, `TcpTestSucceeded : True` na porta 443. | O gov.br bloqueia ICMP (ping e tracert), mas aceita TCP na 443. “Ping falhou” **não** quer dizer “site fora do ar”. |
| 3 · HTTP | `curl -I https://httpbin.org/get` | `HTTP/1.1 200 OK`, `content-type: application/json`, `x-content-type-options: nosniff` | O `-I` mostra só os cabeçalhos: é o primeiro passo para depurar. |
| 4 · API REST | `curl …/users/1` e `curl -X POST …/posts -d {…}` | GET → JSON do usuário. POST → `"id": 101` | GET lê e POST cria. O corpo vai em JSON com `Content-Type: application/json`. |

Observação: `Resolve-DnsName` não produziu saída na sessão automatizada. O `nslookup` cobre o mesmo laboratório.

## 4. Ligação com o projeto (cookies e sessões)

O Carrex Fichas mantém o usuário logado por um **cookie de sessão** assinado (`SECRET_KEY`), com `HttpOnly` e `SameSite=Lax`. Isso é o tópico 5 da aula, “como a web lembra de você”, aplicado ao projeto. O teste `test_cookie_de_sessao_httponly` prova a configuração.
