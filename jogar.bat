@echo off
rem Abre o jogo pelo codigo. Na primeira vez instala o pygame-ce dentro da pasta .venv.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo Preparando o jogo pela primeira vez...
    py -3 -m venv .venv || python -m venv .venv
)
.venv\Scripts\python.exe -c "import pygame" >nul 2>nul || .venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe jogar.py
if errorlevel 1 pause
