@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Complementos do Agente RPPS - v140 Final
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUNBUFFERED=1"
echo.
echo Complementos do Agente RPPS - v140 Final
echo Pasta da aplicacao: "%~dp0"
pushd "%~dp0"
if errorlevel 1 goto sem_pasta
if not exist "iniciar.py" goto incompleto
if not exist "ferramentas\paineis.py" goto incompleto
if not exist "streamlit_app.py" goto incompleto
if not exist "configuracao.py" goto incompleto
if not exist "ferramentas\confirmacao.py" goto incompleto
if not exist "v140\pacote_31.py" goto incompleto
if not exist "requirements.txt" goto incompleto
if not exist "ferramentas\tela.css" goto incompleto
if not exist "dados\arquivos.json" goto incompleto
echo Procurando o ambiente local do projeto...
set "EXE=%LOCALAPPDATA%\AgenteRPPS\Streamlit_140_Final\venv-cpython-313\Scripts\python.exe"
if exist "%EXE%" goto instalado
set "EXE=%LOCALAPPDATA%\AgenteRPPS\Streamlit_140_Final\venv-cpython-312\Scripts\python.exe"
if exist "%EXE%" goto instalado
set "EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if exist "%EXE%" goto instalado
set "EXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if exist "%EXE%" goto instalado
py.exe -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 goto versao312
py.exe -3.13 -c "import sys" >nul 2>&1
if not errorlevel 1 goto versao313
python.exe -c "import sys" >nul 2>&1
if errorlevel 1 goto sem_python
python.exe -B "iniciar.py" --extras
goto resultado
:instalado
echo Python: "%EXE%"
"%EXE%" -B "iniciar.py" --extras
goto resultado
:versao312
py.exe -3.12 -B "iniciar.py" --extras
goto resultado
:versao313
py.exe -3.13 -B "iniciar.py" --extras
goto resultado
:resultado
set "RC=%ERRORLEVEL%"
if "%RC%"=="0" goto sucesso
echo.
echo Falha ao iniciar. Codigo %RC%. Confira as ultimas linhas acima.
goto sair
:sucesso
echo Instalador encerrado.
goto sair
:incompleto
echo Arquivos ausentes. Extraia o ZIP completo para uma pasta nova e abra o iniciador dentro dela.
set "RC=2"
goto sair
:sem_python
echo Python nao localizado. Abra iniciar.py pelo mesmo Python usado no VS Code ou instale Python 3.12 de 64 bits.
set "RC=3"
goto sair
:sem_pasta
echo Nao foi possivel acessar a pasta. Extraia o ZIP para uma pasta local.
set "RC=4"
goto aguardar
:sair
popd
:aguardar
echo.
echo Pressione uma tecla para fechar esta janela.
pause >nul
exit /b %RC%
