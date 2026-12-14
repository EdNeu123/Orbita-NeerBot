@echo off
cd /d "%~dp0"
echo Mantenha esta janela aberta. Para sair, pressione Ctrl+C.
if exist "runtime\python.exe" (
 "runtime\python.exe" -B painel.py
 pause
 exit /b
)
if not exist ".venv\Scripts\python.exe" (
 echo Use Instalar.cmd na primeira execucao.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -B painel.py
pause
