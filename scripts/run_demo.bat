@echo off
REM Run demo script using Python from backend virtual environment

cd /d "%~dp0\.."
call backend\env\Scripts\activate.bat
python scripts\demo.py
pause

