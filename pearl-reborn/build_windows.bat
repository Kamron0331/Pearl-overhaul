@echo off
setlocal
cd /d "%~dp0"
py -3 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
pyinstaller --noconfirm --clean --windowed --name PearlReborn --collect-all PySide6 main.py
if errorlevel 1 exit /b 1
echo Build complete: dist\PearlReborn\PearlReborn.exe
pause
