@echo off
rem ============================================================================
rem  Carrex Fichas - execucao em um clique (Windows)
rem  Cria o ambiente, instala dependencias, roda os testes, carrega dados de
rem  demonstracao (ficticios) e abre o sistema em http://127.0.0.1:5000
rem ============================================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0mvp"

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo  Python nao encontrado. Instale o Python 3.10 ou mais novo em
  echo  https://www.python.org/downloads/  marcando "Add python.exe to PATH".
  echo.
  pause
  exit /b 1
)
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
  echo  Este projeto precisa do Python 3.10 ou mais novo.
  python --version
  pause
  exit /b 1
)

rem O ambiente virtual fica num caminho curto e fixo, fora da pasta do projeto.
rem Motivo: o Windows limita caminhos a 260 caracteres; se o zip for extraido em
rem pastas de nome longo, as bibliotecas dentro de um .venv local passam do limite.
set "VENV=%LOCALAPPDATA%\CarrexFichas\venv"
set "PY=%VENV%\Scripts\python.exe"

if not exist "%PY%" (
  echo [1/4] Criando o ambiente virtual em %VENV% ...
  python -m venv "%VENV%" || goto erro
) else (
  echo [1/4] Ambiente virtual ja existe em %VENV%.
)

echo [2/4] Instalando dependencias ...
"%PY%" -m pip install -q --disable-pip-version-check -r requirements.txt || goto erro

echo [3/4] Rodando os testes automatizados ...
"%PY%" -m pytest -q -p no:cacheprovider
if errorlevel 1 echo  ATENCAO: algum teste falhou. O sistema vai abrir mesmo assim.

rem Senha SOMENTE de demonstracao. O codigo nao tem senha fixa (ver Book, Ficha 17 - OWASP A07).
if not defined CARREX_ADMIN_SENHA set "CARREX_ADMIN_SENHA=Professor2026"

cd src
if not exist "instance\carrex.db" (
  echo [4/4] Criando dados de demonstracao ficticios ...
  "%PY%" seed_demo.py || goto erro
) else (
  echo [4/4] Banco de demonstracao ja existe ^(apague mvp\src\instance\carrex.db para recomecar^).
)

echo.
echo  ==================================================================
echo   Sistema no ar:  http://127.0.0.1:5000
echo   PROFESSOR:      professor@carrex.local   senha: ProfCeub2026
echo   Administrador:  admin@carrex.local   senha: %CARREX_ADMIN_SENHA%
echo   Motorista:      joao@carrex.local    senha: Demo2026Carrex
echo   Cliente:        contato@alfa.local   senha: Demo2026Carrex
echo   Para encerrar:  feche esta janela ou pressione Ctrl+C
echo  ==================================================================
echo.
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
"%PY%" app.py
goto :eof

:erro
echo.
echo  Ocorreu um erro. Veja a mensagem acima e o guia em book\19_Guia_Reproducao.md
pause
exit /b 1
