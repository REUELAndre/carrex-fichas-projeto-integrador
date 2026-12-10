PROJETO INTEGRADOR — DESENVOLVIMENTO DE SISTEMAS · CEUB 2026/2 · Prof. Uender Amaral
Aluno: Reuel Andre Amarro Santos · RA 56405607 · trabalho individual

ATIVIDADE FINAL (novembro e dezembro): Carrex Fichas, a cópia adaptada do sistema Carrex
Repositório no GitHub: {{GITHUB_URL}}
Arquivo enviado: {{ZIP_NOME}}

Professor, envio num único arquivo .zip as atividades de agosto, setembro e outubro e a atividade final, que reúne novembro e dezembro. Cada parte está numa pasta separada.

A atividade final é o Carrex Fichas. É uma cópia adaptada do sistema que a transportadora usa no dia a dia, refeita em Flask para o Projeto Integrador. Ele controla cada ficha de coleta e entrega da rota Goiânia ⇄ Brasília, do papel até o pagamento do frete. Todos os dados de colaboradores e clientes da cópia são fictícios. O sistema original da empresa não faz parte da entrega e não foi alterado.


============================================================
1. ACESSO DO PROFESSOR
============================================================
Endereço (depois de executar):  http://127.0.0.1:5000
Login do professor:              professor@carrex.local
Senha:                           ProfCeub2026
Perfil:                          administrador (acesso a todas as telas)

Outros usuários para ver o acesso por perfil:
- Motorista (só vê a própria rota):   joao@carrex.local  /  Demo2026Carrex
- Cliente (só vê as próprias fichas): contato@alfa.local /  Demo2026Carrex


============================================================
2. PASSO A PASSO PARA EXECUTAR A ATIVIDADE FINAL (CÓPIA CARREX)
============================================================
O único pré-requisito é ter o Python 3.10 ou mais novo. Não precisa de banco de dados, Docker nem configuração.

Passo 1 — Instalar o Python (pule se já tiver)
  - Baixe em https://www.python.org/downloads/
  - Na instalação, marque a opção "Add python.exe to PATH".
  - Para conferir, abra o PowerShell e digite: python --version (deve aparecer 3.10 ou mais).

Passo 2 — Pegar o projeto (escolha um dos dois)
  a) Pelo zip: descompacte o arquivo e abra a pasta
     04_Atividade_Final_Carrex\Projeto_Carrex_Fichas
  b) Pelo GitHub: no PowerShell, rode
     git clone {{GITHUB_URL}}
     e depois abra a pasta carrex-fichas-projeto-integrador.

Passo 3 — Executar
  - Windows: dê dois cliques no arquivo executar.bat.
    Se o Windows mostrar "O Windows protegeu o computador", clique em "Mais informações" e depois em "Executar assim mesmo".
  - Linux ou macOS: abra o terminal na pasta e rode bash executar.sh.

Passo 4 — Aguardar (cerca de 1 minuto na primeira vez)
  A janela mostra quatro etapas:
    [1/4] cria o ambiente virtual Python (numa pasta curta do Windows, %LOCALAPPDATA%\CarrexFichas, para evitar o limite de tamanho de caminho);
    [2/4] instala Flask, Flask-SQLAlchemy e pytest;
    [3/4] roda os 90 testes automatizados (deve aparecer "90 passed");
    [4/4] cria os dados de demonstração fictícios.
  Em seguida aparece o quadro com os logins, e o navegador abre sozinho em http://127.0.0.1:5000.
  Se o navegador não abrir, digite esse endereço manualmente.

Passo 5 — Entrar
  Use professor@carrex.local / ProfCeub2026.

Passo 6 — Encerrar
  Feche a janela preta ou pressione Ctrl+C nela. Para usar de novo, basta repetir o Passo 3 (da segunda vez é mais rápido).
  Os dados ficam salvos. Para recomeçar do zero, apague o arquivo mvp\src\instance\carrex.db.

Execução manual (sem o executar.bat), no PowerShell, dentro da pasta do projeto.
  Dica: descompacte o zip numa pasta de caminho curto, como C:\Carrex, porque o Windows limita caminhos a 260 caracteres.
  cd mvp
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  python -m pip install -r requirements.txt
  python -m pytest -q
  $env:CARREX_ADMIN_SENHA = "Professor2026"
  cd src
  python seed_demo.py
  python app.py
  Se o PowerShell bloquear o Activate.ps1, rode antes:
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Roteiro sugerido para conferir o sistema (5 minutos)
  1. Fichas: são 5 fichas em estados diferentes. Filtre por EM_ROTA.
  2. Abra a ficha 3 (Depósito Norte, PENDENTE). Note que só aparecem os botões permitidos para esse estado. Também é possível Editar ou Excluir, porque ela ainda está pendente.
  3. Vincule a ficha à rota "GYN → BSB manhã" e clique em EM_ROTA. Os botões Editar e Excluir somem, porque ficha que já saiu não pode ser apagada, só cancelada.
  4. Saia e entre como joao@carrex.local. O motorista vê só as fichas da rota dele e só pode marcar COLETADO, TENTATIVA ou PROBLEMA.
  5. Ainda como motorista, digite /clientes na barra de endereço. A resposta é "403", acesso negado.
  6. Volte como professor. Na ficha 3, o histórico mostra quem fez cada mudança. Dê baixa no frete.
  7. Abra o Painel: os totais vêm da API /api/v1, sem acesso direto ao banco.

Problemas comuns
  - "Python não encontrado": instale o Python marcando "Add python.exe to PATH" e abra a pasta de novo.
  - "Muitas tentativas" (erro 429): foram 5 senhas erradas seguidas. Aguarde 5 minutos ou feche e abra o executar.bat.
  - Porta 5000 ocupada: feche outro programa que use essa porta e execute de novo.


============================================================
3. COMO FUNCIONA A ATIVIDADE FINAL
============================================================
Problema: na transportadora, cada coleta e entrega vira uma ficha de papel, e o estado dela fica espalhado entre fotos de WhatsApp e planilhas. O frete esquecido vira "fiado".

O que o sistema faz:
  - Emite fichas de coleta e entrega com cliente, destinatário e valor do frete. A numeração é separada por direção (GYN→BSB e BSB→GYN).
  - Controla o estado de cada ficha com uma máquina de estados:
    PENDENTE → EM_ROTA → ENTREGUE ou COLETADO; também TENTATIVA, PROBLEMA, NA_BASE, RETIRADO_NA_BASE e CANCELADO.
    Uma ficha concluída não pode ser reaberta, e uma coleta não pode terminar como "entregue".
  - Separa o acesso por perfil:
    - o administrador faz tudo;
    - motorista e ajudante só veem e alteram as fichas da própria rota;
    - o cliente só acompanha as próprias fichas, sem ver telefones de terceiros.
  - Registra o histórico de quem mudou cada estado e quando, e permite dar baixa no frete.
  - Tem CRUD completo com regra de negócio: editar e excluir só fichas PENDENTES; depois disso, cancelar.
  - Oferece uma API REST em /api/v1 (listar, detalhar, criar, mudar estado, excluir e resumo) e um Painel que conversa só com a API.

Como foi construído:
  - Três incrementos, cada um com decisão go/no-go:
    - Incremento 1 (10/11): emitir e listar fichas.
    - Incremento 2 (24/11): estados, perfis e segurança.
    - Incremento 3 (08/12): API e painel.
  - Depois vieram a v1.1 (CRUD completo) e a v1.2 (execução em um clique e acesso do professor).
  - Tudo está no histórico do Git, com as tags inc1, inc2, v1.0, v1.1 e v1.2.
  - Arquitetura em camadas, como no modelo OS_OFB:
    - servicos.py: regra de negócio pura;
    - models.py: banco de dados SQLite;
    - app.py: telas;
    - api.py: API;
    - seguranca.py: controles de segurança.
  - Segurança (OWASP Top 10) com antes e depois. O Incremento 1 tinha a senha 1234 e a chave da sessão escritas no código. O Incremento 2 corrigiu isso com:
    - hash scrypt com sal;
    - token CSRF;
    - cabeçalhos de segurança;
    - limite de tentativas de login;
    - senha forte.
    O "antes" pode ser conferido no histórico do Git (tag inc1).
  - 90 testes automatizados (pytest):
    - regra de negócio (31);
    - fluxo ponta a ponta (6);
    - segurança (19);
    - API (13);
    - CRUD (21).

Onde está cada coisa:
  - Projeto_Carrex_Fichas\README.md: visão geral e execução.
  - Projeto_Carrex_Fichas\book\: o Book com as Fichas 1 a 20. Comece por 00_INDICE.md.
    - Ficha 15: arquitetura e ADRs.
    - Ficha 16: registro de cada incremento.
    - Ficha 17: testes e segurança.
    - Ficha 18: validação com o usuário.
    - Ficha 19: guia de reprodução.
    - Ficha 20: retrospectiva e pitch.
  - Projeto_Carrex_Fichas\docs\: a pasta pedida no checklist de entrega. Contém:
    - os ADRs, um por arquivo (ADR-001 a ADR-005);
    - os diagramas de camadas, de modelo de dados e da máquina de estados;
    - o contrato da API (OpenAPI 3, conferido com as rotas do código);
    - o quadro de tarefas, com as histórias classificadas E/I/D/F;
    - o Kit de Artefatos da disciplina preenchido (Kit_Artefatos_Carrex.xlsx).
  - Projeto_Carrex_Fichas\evidencias\: saídas dos testes de cada versão e prints das telas.
  - Notas de cada versão: na aba Releases do GitHub (v1.0, v1.1 e v1.2) e no CHANGELOG.md.
  - Atividade_Final_Novembro_Dezembro_Carrex.pdf: todo o conteúdo de novembro e dezembro num só documento.
  - Roteiro_Apresentacao_Demo_Day.pdf: roteiro da apresentação de 15/12.

Observação: a Ficha 18 traz o roteiro e o instrumento de validação com o usuário. Os resultados das sessões com o administrativo e os motoristas serão registrados quando as sessões forem feitas.


============================================================
4. AGOSTO — Ciclo 1 (pasta 01_Agosto)
============================================================
Todas as atividades do Ciclo 1 foram aplicadas ao mesmo tema, a transportadora. O PDF 01_Agosto_2026_Atividades.pdf reúne os relatórios, as saídas e os prints.

Aula 1 · Unidade 1 — Introdução ao Desenvolvimento Web (pasta aula01_u1_pagina_inicial)
  - O que é: página HTML de apresentação, com estrutura semântica (header, main, section, footer) e CSS separado.
  - Como funciona: o HTML organiza o conteúdo e o CSS cuida da aparência. No DevTools (F12), dá para ver a árvore do DOM, a aba Rede e o modo celular.
  - Como executar: dê dois cliques em index.html.

Aula 2 · Unidade 2 — Protocolos da Web, AV1 (pasta aula02_u2_protocolos)
  - O que é: os três entregáveis da AV1, que são o relatório de 5 requisições reais, o mini-cliente de API e os 4 laboratórios.
  - Como funciona:
    - O relatório (RELATORIO_U2_Protocolos.md) analisa método, status, cabeçalhos e tempo de cada requisição. Duas delas vão para o próprio Carrex: 302 para o login e 401 na API.
    - O mini-cliente faz GET e POST numa API pública e trata erros de rede, de HTTP e de JSON.
    - Os laboratórios mostram DNS (nslookup), TCP/IP (ping, tracert e Test-NetConnection), HTTP (curl -I) e API REST (GET e POST).
    - Os IPs da minha rede foram ocultados nas evidências.
  - Como executar (precisa de internet):
    - python mini_cliente_api.py
    - Para medir as requisições: python medir_requisicoes.py. Esse script usa o sistema da atividade final; rode-o com o Python do ambiente criado pelo executar.bat.
  - Evidências: pasta evidencias\ (lab1 a lab4, saída do mini-cliente e medições).

Aula 3 · Unidade 3 — Front-end em 8 sprints (pasta aula03_u3_frontend)
  - O que é: os 8 sprints do Conecta Bairro refeitos como uma "vitrine de serviços" da Carrex (pasta carrex-vitrine).
  - Como funciona, sprint a sprint:
    1. Página com identidade visual.
    2. Grade responsiva.
    3. Busca sem acento, contador, favoritos e tema escuro.
    4. Dados vindos de dados.json via fetch, com mensagem de erro.
    5. A mesma tela com componentes Vue (componentes.html).
    6. API própria em FastAPI (backend\main.py, GET /servicos).
    7. Dockerfile e docker-compose.
    8. Quadro de decisão código × low-code.
  - Como executar:
    - Front-end: na pasta carrex-vitrine, rode servir_front.cmd (ou python -m http.server 8080) e abra http://127.0.0.1:8080
    - API: pip install -r backend\requirements.txt e depois servir_api.cmd; abra a vitrine com ?api=1 no final do endereço.
    - Testes da API: na pasta backend, pip install pytest httpx e depois python -m pytest (resultado: 6 passed).
  - Evidências: SPRINTS_U3_Frontend.md e os prints em evidencias\.

Aula 4 · Unidade 6 — Segurança em Aplicações Web (pasta aula04_u6_seguranca)
  - O que é:
    - execução do laboratório Conecta Bairro_SIC do professor, com 6 testes verdes e as demonstrações de antes e depois de SQL Injection, XSS, CSRF e senha com hash;
    - a matriz ataque → defesa → prova aplicada ao Carrex (MATRIZ_U6_Seguranca.md).
  - Como funciona: cada ataque é mostrado contra a versão vulnerável e bloqueado na versão segura. A matriz liga cada ataque à defesa e ao teste que prova a defesa no Carrex (19 testes de segurança).
  - Como executar:
    - O laboratório roda a partir do pacote do professor: python lab.py tudo.
    - No Carrex, rode na pasta mvp do projeto final: python -m pytest tests\test_seguranca.py
  - Evidências: evidencias\demos.txt, testes.txt, headers.txt e carrex_test_seguranca.txt.


============================================================
5. SETEMBRO — Full stack e da ideia ao projeto (pasta 02_Setembro)
============================================================
Aula 5 · Unidades 4 e 5 — Arquitetura e Full Stack (pasta aula05_u4u5_fullstack)
  - O que é: execução do modelo OS_OFB (11 testes) e aplicação da mesma arquitetura em camadas ao Carrex, com CRUD completo e regra de negócio.
  - Como funciona:
    - Criar, listar, editar e excluir fichas, pelas telas e pela API.
    - A API responde com o código HTTP correto: 201 ao criar, 204 ao excluir, 400 para dado inválido, 403 para perfil sem permissão, 404 quando não existe e 409 quando a regra impede.
    - Só fichas PENDENTES podem ser editadas ou excluídas.
  - Como executar: na pasta mvp do projeto final, rode python -m pytest tests\test_crud.py (21 passed).
  - Evidências: REGISTRO_U4_U5_FullStack.md, os_ofb_pytest.txt e carrex_test_crud.txt.

Aula 6 · Revisão Conclusiva do Ciclo 1 (pasta aula06_revisao_conclusiva)
  - O que é: as quatro tarefas da revisão:
    - trabalho individual;
    - três ideias de projeto;
    - tema e capítulo escolhidos para releitura (Sommerville 6.3.1 e Martin);
    - repositório criado.
  - Como executar: é um documento; leia REGISTRO_Revisao_Conclusiva.md.

Aulas 7 a 9 · Da ideia ao projeto — Fichas 1 a 10 (arquivo Fichas_01_a_10_Caderno_de_Dinamicas.md)
  - O que é: o Caderno de Dinâmicas preenchido com o tema Carrex:
    - classificação problema × solução;
    - três ideias e matriz de decisão (Carrex com 24 pontos);
    - entrevista e enunciado;
    - pitch v2;
    - escopo mínimo;
    - ADR-001;
    - proposta de uma página;
    - repositório e checklist.


============================================================
6. OUTUBRO — Ciclo 2: hipóteses, histórias e modelo (pasta 03_Outubro)
============================================================
  - Ficha 11: canvas de hipóteses H1 a H4, priorizadas por risco × incerteza (Gothelf & Seiden).
  - Ficha 12: roteiro dos 3 incrementos, com critério de go/no-go e Definição de Pronto (Cohn e Pressman).
  - Ficha 13: histórias de usuário com critérios Dado/Quando/Então, cada uma ligada ao teste que a prova.
  - Ficha 14: modelo de dados (diagrama ER) e máquina de estados da ficha, com quem pode fazer cada transição (Sommerville 5.4.2).
  - Entrega do mês: EP1, Book v1 (20/10).
  - Como ler: 03_Outubro_2026_Atividades.pdf (as mesmas fichas também estão no Book do projeto final).
