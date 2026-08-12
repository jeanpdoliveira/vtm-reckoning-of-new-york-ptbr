"""Gera os .bat do Windows com terminador CRLF e sintaxe de cmd.exe.

Escrito como script porque o descarte de saida do Windows e a palavra "nul",
que e facilmente confundida com o equivalente do Unix ao passar por um shell.
"""

from pathlib import Path

DESCARTE = ">" + "nul 2>" + "nul"

APLICAR = f"""@echo off
chcp 65001 {DESCARTE}
cd /d "%~dp0"
setlocal

rem O launcher py.exe vem com o instalador oficial mesmo sem "Add to PATH".
rem Testar EXECUCAO, nao presenca: o Windows 10/11 poe um stub da Loja em
rem WindowsApps\\python.exe que esta no PATH e nao e Python de verdade.
set "PY="
py -3 -c "import sys" {DESCARTE} && set "PY=py -3"
if not defined PY python -c "import sys" {DESCARTE} && set "PY=python"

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
"""

DESFAZER = f"""@echo off
chcp 65001 {DESCARTE}
cd /d "%~dp0"
setlocal
set "PY="
py -3 -c "import sys" {DESCARTE} && set "PY=py -3"
if not defined PY python -c "import sys" {DESCARTE} && set "PY=python"
if not defined PY (
    echo Python nao encontrado.
    echo Use a verificacao de integridade da Steam para voltar ao original.
    pause
    exit /b 1
)
%PY% aplicar.py --restaurar
pause
"""

aqui = Path(__file__).resolve().parent
for nome, texto in (("Aplicar-Traducao.bat", APLICAR),
                    ("Desfazer-Traducao.bat", DESFAZER)):
    caminho = aqui / nome
    caminho.write_bytes(texto.replace("\n", "\r\n").encode("ascii"))
    print(f"{nome}: {caminho.stat().st_size} bytes")
