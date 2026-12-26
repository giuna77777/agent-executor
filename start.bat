@echo off
cd /d "%~dp0"

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000/docs"
uvicorn app.main:app --reload

pause