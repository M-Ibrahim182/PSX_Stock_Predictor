@echo off
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
    echo Follow the setup steps in Deliverable 3\README.md first.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m streamlit run "Deliverable 3/app.py"
if errorlevel 1 pause
