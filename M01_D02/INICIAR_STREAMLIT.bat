@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -B iniciar.py
    goto termino
)
py -3.13 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3.13 -B iniciar.py
    goto termino
)
python -c "import sys" >nul 2>&1
if errorlevel 1 (
    echo Instale o Python 3.12 de 64 bits com a opcao Add Python to PATH.
    pause
    exit /b 1
)
python -B iniciar.py
:termino
if errorlevel 1 (
    echo Confira o arquivo LEIA_ME.txt.
    pause
    exit /b 1
)
endlocal
