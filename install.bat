@echo off
setlocal
cd /d "%~dp0"
py -3 -m pip install --upgrade pip
if errorlevel 1 goto :error
py -3 -m pip install -r requirements.txt
if errorlevel 1 goto :error
py -3 steam_studio.py
exit /b %errorlevel%
:error
echo Installation failed.
pause
exit /b 1
