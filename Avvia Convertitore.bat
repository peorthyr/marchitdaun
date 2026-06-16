@echo off
REM Avvia il Convertitore in Markdown senza finestra del terminale visibile.
REM Doppio click su questo file per usare il programma.

cd /d "%~dp0"

if not exist ".venv\Scripts\pythonw.exe" (
    echo.
    echo  Ambiente non trovato. Esegui prima "Installa.bat".
    echo.
    pause
    exit /b 1
)

start "" ".venv\Scripts\pythonw.exe" "app\gui.py"
