@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || goto pasta
set "zip=Agente_RPPS_Streamlit_v140_R4.zip"
set "soma=b6f7cc1bdd32f23dab908c093564eba69911460e8263bc1cc97ab945720b146f"
if exist "%zip%" goto conferir
if not exist "%zip%.001" goto faltam
if not exist "%zip%.002" goto faltam
set "parcial=%zip%.tmp-%RANDOM%-%RANDOM%"
if exist "%parcial%" goto falha
echo Reunindo as duas partes do Streamlit v140 R4...
copy /b /-y "%zip%.001"+"%zip%.002" "%parcial%" <nul >nul
if errorlevel 1 goto falha
set "arquivo=%parcial%"
call :validar
if errorlevel 1 goto invalido
ren "%parcial%" "%zip%"
if errorlevel 1 goto falha
goto pronto

:conferir
echo O ZIP ja existe. Conferindo sem substituir...
set "arquivo=%zip%"
call :validar
if errorlevel 1 goto invalido
:pronto
echo ZIP conferido com sucesso.
echo %zip%
echo Extraia todo o ZIP em uma pasta nova e leia Agente_RPPS\LEIA_ME.txt.
popd
pause
exit /b 0

:validar
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if ((Get-FileHash -LiteralPath $env:arquivo -Algorithm SHA256).Hash -ne $env:soma) { exit 1 }"
exit /b %errorlevel%

:faltam
echo Coloque os arquivos .001 e .002 nesta pasta, mantendo os nomes originais.
goto erro
:invalido
echo Nao foi possivel confirmar a integridade de "%arquivo%".
echo Confira o PowerShell e os arquivos baixados. Nenhum ZIP foi substituido.
goto erro
:falha
echo Nao foi possivel criar o ZIP. Verifique a pasta e o espaco disponivel.
:erro
popd
pause
exit /b 1
:pasta
echo Nao foi possivel acessar a pasta das partes.
pause
exit /b 1
