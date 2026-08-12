@echo off
chcp 65001 >nul 2>nul
cd /d "%~dp0"
setlocal
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys" >nul 2>nul && set "PY=python"
if not defined PY (
    echo Python nao encontrado.
    echo Use a verificacao de integridade da Steam para voltar ao original.
    pause
    exit /b 1
)
%PY% aplicar.py --restaurar
pause
