@echo off
rem Sprint 4: o fetch precisa de um servidor. Abre http://127.0.0.1:8080
cd /d "%~dp0"
python -m http.server 8080 --bind 127.0.0.1
