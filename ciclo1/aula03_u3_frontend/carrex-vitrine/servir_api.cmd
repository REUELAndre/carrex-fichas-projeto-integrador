@echo off
rem Sprint 6: sobe a API FastAPI em http://127.0.0.1:8000 (usa o venv da pasta ciclo1)
cd /d "%~dp0backend"
"%~dp0..\..\.venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
