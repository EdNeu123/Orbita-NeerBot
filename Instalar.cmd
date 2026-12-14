@echo off
cd /d "%~dp0"
python -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,13)" || goto python
if not exist ".venv\Scripts\python.exe" python -m venv .venv
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto erro
call Painel.cmd
exit /b
:python
echo Instale Python 3.11 a 3.13 com a opcao Add Python to PATH e tente novamente.
:erro
pause
exit /b 1
