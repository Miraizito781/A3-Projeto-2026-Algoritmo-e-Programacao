@echo off
rem Roda os testes e gera o executavel do Windows na pasta dist.
rem Se der erro de caminho muito longo, copie o projeto para uma pasta curta (ex.: C:\FFI).
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    py -3 -m venv .venv || python -m venv .venv
)
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt || goto erro
.venv\Scripts\python.exe -m pytest -q || goto erro
.venv\Scripts\python.exe scripts\compilar.py || goto erro
echo.
echo Pronto! O jogo esta em executavel\FootballFrontier.exe
pause
exit /b 0
:erro
echo.
echo Nao deu certo. Leia a mensagem acima.
pause
exit /b 1
