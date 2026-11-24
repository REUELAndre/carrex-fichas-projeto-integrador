@echo off
rem Sobe o Carrex Fichas em http://127.0.0.1:5000 usando o ambiente virtual do projeto.
cd /d "%~dp0src"
"%~dp0.venv\Scripts\python.exe" app.py
