#!/usr/bin/env bash
# Carrex Fichas - execução em um comando (Linux / macOS):  bash executar.sh
set -e
cd "$(dirname "$0")/mvp"

PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ]; then echo "Instale o Python 3.10 ou mais novo."; exit 1; fi
"$PY" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" || { echo "Precisa do Python 3.10+"; exit 1; }

[ -x .venv/bin/python ] || { echo "[1/4] Criando o ambiente virtual..."; "$PY" -m venv .venv; }
echo "[2/4] Instalando dependências..."
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt
echo "[3/4] Rodando os testes..."
.venv/bin/python -m pytest -q -p no:cacheprovider || echo "ATENÇÃO: algum teste falhou."

# Senha SOMENTE de demonstração (o código não tem senha fixa - Book, Ficha 17).
export CARREX_ADMIN_SENHA="${CARREX_ADMIN_SENHA:-Professor2026}"
cd src
[ -f instance/carrex.db ] || { echo "[4/4] Criando dados de demonstração fictícios..."; ../.venv/bin/python seed_demo.py; }

echo
echo "Sistema no ar: http://127.0.0.1:5000"
echo "PROFESSOR:     professor@carrex.local / ProfCeub2026"
echo "Administrador: admin@carrex.local / $CARREX_ADMIN_SENHA"
echo "Motorista:     joao@carrex.local / Demo2026Carrex"
echo "Cliente:       contato@alfa.local / Demo2026Carrex"
../.venv/bin/python app.py
