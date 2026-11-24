@echo off
rem Sprint 6: sobe a API FastAPI em http://127.0.0.1:8000
rem Antes, uma vez: python -m venv .venv  e  .venv\Scripts\activate  e  pip install -r backend\requirements.txt
cd /d "%~dp0backend"
python -m uvicorn main:app --host 127.0.0.1 --port 8000
