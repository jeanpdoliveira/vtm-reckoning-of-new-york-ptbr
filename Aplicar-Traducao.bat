@echo off
chcp 65001 >nul 2>nul
cd /d "%~dp0"
setlocal

rem O launcher py.exe vem com o instalador oficial mesmo sem "Add to PATH".
rem Testar EXECUCAO, nao presenca: o Windows 10/11 poe um stub da Loja em
rem WindowsApps\python.exe que esta no PATH e nao e Python de verdade.
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys" >nul 2>nul && set "PY=python"

if not defined PY (
    echo.
    echo Python nao encontrado.
    echo Baixe em https://www.python.org/downloads/ e marque a caixa
    echo "Add Python to PATH" durante a instalacao.
    echo.
    pause
    exit /b 1
)

echo Instalando dependencias...
%PY% -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo Falha ao instalar dependencias.
    pause
    exit /b 1
)

%PY% aplicar.py %*
pause
