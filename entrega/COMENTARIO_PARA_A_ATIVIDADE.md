Projeto Integrador — Desenvolvimento de Sistemas · CEUB 2026/2 · Prof. Uender Amaral
Aluno: Reuel Andre Amarro Santos · RA 56405607 · trabalho individual

Repositório no GitHub: {{GITHUB_URL}}
Arquivo enviado: {{ZIP_NOME}}

Professor, envio no mesmo arquivo .zip todas as atividades de agosto a dezembro, separadas por mês, e o projeto completo. Todas as atividades foram aplicadas a um único tema: o Carrex Fichas, um sistema para uma transportadora pequena da rota Goiânia ⇄ Brasília. O sistema controla cada ficha de coleta e entrega, do papel até o pagamento do frete. O projeto é uma cópia adaptada de um sistema real. Todos os dados de colaboradores e clientes foram trocados por dados fictícios, e o sistema original não faz parte da entrega.

COMO EXECUTAR
- Pré-requisito: Python 3.10 ou mais novo.
- Windows: abra a pasta 06_Projeto_Carrex_Fichas e dê dois cliques em executar.bat.
- Linux ou macOS: rode bash executar.sh na mesma pasta.
- O script cria o ambiente, instala as dependências, roda os 90 testes automatizados, carrega os dados de demonstração e abre http://127.0.0.1:5000.

LOGIN DO PROFESSOR
- E-mail: professor@carrex.local
- Senha: ProfCeub2026
- Perfil: administrador, com acesso a tudo.
- Para ver o sistema como motorista: joao@carrex.local / Demo2026Carrex
- Para ver como cliente: contato@alfa.local / Demo2026Carrex

------------------------------------------------------------
AGOSTO — Ciclo 1: construir (pasta 01_Agosto)
------------------------------------------------------------
- Aula 1 · Unidade 1 (Introdução ao Desenvolvimento Web): página HTML semântica de apresentação, com CSS separado. Usei o DevTools (Elementos, Rede e Modo dispositivo) e fiz o primeiro commit.
- Aula 2 · Unidade 2 (Protocolos da Web), AV1:
  (1) Relatório de 5 requisições reais com método, status, cabeçalhos e tempo. São três para serviços públicos e duas para o próprio Carrex: 302 para o login e 401 em JSON na API.
  (2) Mini-cliente de API em Python que faz GET e POST e trata erros de rede, de HTTP e de JSON.
  (3) Os 4 laboratórios executados: DNS (nslookup), TCP/IP (ping, tracert e Test-NetConnection), HTTP (curl -I) e API REST (GET e POST). Os IPs da minha rede foram ocultados nas evidências.
- Aula 3 · Unidade 3 (Front-end): os 8 sprints do Conecta Bairro refeitos como uma "vitrine de serviços" da Carrex.
  - Página e grade responsiva.
  - Busca sem acento, contador, favoritos e tema escuro.
  - Dados via fetch, com tratamento de erro.
  - Componentes em Vue.
  - API em FastAPI com 6 testes.
  - Dockerfile e docker-compose.
  - Quadro de decisão código × low-code.
  Prints de cada sprint em evidencias/.
- Aula 4 · Unidade 6 (Segurança): executei o laboratório Conecta Bairro_SIC (6 testes verdes e as demonstrações de antes e depois de SQL Injection, XSS, CSRF e senha com hash). Depois montei a matriz ataque → defesa → prova aplicada ao Carrex, com 19 testes de segurança.

------------------------------------------------------------
SETEMBRO — Full stack e da ideia ao projeto (pasta 02_Setembro)
------------------------------------------------------------
- Aula 5 · Unidades 4 e 5 (Arquitetura e Full Stack): executei o modelo OS_OFB (11 testes) e apliquei a mesma arquitetura em camadas ao Carrex: servicos.py, models.py, app.py e api.py. Entreguei o CRUD completo com regra de negócio: só o administrador edita ou exclui, e só fichas PENDENTES. Ficha que já saiu para a rua só pode ser cancelada, para manter o histórico. A API responde com os códigos HTTP corretos (201, 204, 400, 403, 404, 409). São 21 testes de CRUD.
- Aula 6 · Revisão Conclusiva: três ideias de projeto, tema e capítulo escolhidos para releitura (Sommerville 6.3.1 e Martin) e repositório criado.
- Aulas 7 a 9 · Da ideia ao projeto (Caderno de Dinâmicas): Fichas 1 a 10, que são:
  - classificação problema × solução;
  - três ideias e matriz de decisão (Carrex com 24 pontos);
  - entrevista e enunciado revisado;
  - pitch v2;
  - escopo mínimo E·I·D·F;
  - ADR-001;
  - proposta de uma página;
  - repositório e checklist.

------------------------------------------------------------
OUTUBRO — Ciclo 2: hipóteses, histórias e modelo (pasta 03_Outubro)
------------------------------------------------------------
- Ficha 11: canvas de hipóteses H1 a H4, priorizadas por risco × incerteza (Gothelf & Seiden).
- Ficha 12: roteiro de 3 incrementos com critério de go/no-go e Definição de Pronto (Cohn e Pressman).
- Ficha 13: histórias com critérios Dado/Quando/Então, cada uma ligada ao teste que a prova.
- Ficha 14: modelo de dados (diagrama ER) e máquina de estados da ficha, com quem pode fazer cada transição (Sommerville 5.4.2).
- EP1 (20/10): Book v1.

------------------------------------------------------------
NOVEMBRO — Arquitetura, Incrementos 1 e 2 (pasta 04_Novembro)
------------------------------------------------------------
- Ficha 15: diagrama de camadas e ADR-001 a ADR-005, com contexto, decisão, alternativas, consequências e fundamentação.
- EP2 (10/11), Incremento 1: emitir e listar fichas com persistência em SQLite e login. 13 testes.
- Ficha 17: plano de testes e segurança OWASP com antes e depois. O Incremento 1 tinha a senha 1234 e a chave da sessão escrita no código. O Incremento 2 corrigiu isso com:
  - hash scrypt com sal;
  - token CSRF;
  - cabeçalhos de segurança;
  - limite de tentativas de login;
  - senha forte.
  O "antes" pode ser conferido no histórico do Git (tag inc1).
- Ficha 18: roteiro e instrumento de validação com o usuário (administrativo e motorista), com as tarefas cronometradas da hipótese H1.
- EP3 (24/11), Incremento 2: máquina de estados, acesso por perfil (motorista só vê a própria rota; cliente só vê as próprias fichas), rotas, histórico de quem mudou cada estado e baixa do frete. 56 testes.

------------------------------------------------------------
DEZEMBRO — Release e Demo Day (pasta 05_Dezembro)
------------------------------------------------------------
- EP4 (08/12), Incremento 3: API REST /api/v1 (listar, detalhar, criar, mudar estado e excluir) e um painel que conversa só com a API. Também inclui Docker e dados de demonstração. Release v1.0 com 69 testes, depois v1.1 com o CRUD (90 testes) e v1.2 com a execução em um clique.
- Ficha 19: guia de reprodução, do zero ao sistema rodando.
- Ficha 20: retrospectiva, decisões com autor e obra e pitch final.
- Roteiro de apresentação do Demo Day (15/12): 5 blocos em 18 minutos, demonstração passo a passo e perguntas prováveis da arguição.

------------------------------------------------------------
PROJETO COMPLETO (pasta 06_Projeto_Carrex_Fichas = repositório do GitHub)
------------------------------------------------------------
- Tecnologias: Python 3, Flask, Flask-SQLAlchemy, SQLite e pytest, na mesma estrutura do modelo OS_OFB.
- Qualidade: 90 testes automatizados verdes, divididos em regra de negócio, fluxo ponta a ponta, segurança, API e CRUD.
- Versionamento: um commit por incremento, com as tags inc1, inc2, v1.0, v1.1 e v1.2.
- Documentação: o Book com as Fichas 1 a 20 está na pasta book/ e começa em book/00_INDICE.md. As evidências (saídas dos testes e prints das telas) estão em evidencias/.
- Dados: todos fictícios. Nenhum dado real de colaborador ou cliente da transportadora foi usado.
