@echo off
setlocal
cd /d "%~dp0"
py -3.12 -V
if errorlevel 1 goto missing
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" reproduce.py
if errorlevel 1 goto failed
echo TRACE verification succeeded.
pause
exit /b 0
:missing
echo Install Python 3.12 with the Python launcher and try again.
:failed
echo TRACE stopped. See the error above.
pause
exit /b 1
