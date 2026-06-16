@echo off
REM Prepara il programma su un nuovo PC: crea l'ambiente Python e installa tutto.
REM Da eseguire UNA SOLA VOLTA, la prima volta. Richiede Python 3.10+ installato.

cd /d "%~dp0"
echo ============================================
echo   Installazione Convertitore in Markdown
echo ============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo  ERRORE: Python non e' installato o non e' nel PATH.
    echo  Scaricalo da https://www.python.org/downloads/  ^(spunta "Add to PATH"^)
    echo.
    pause
    exit /b 1
)

echo  [1/2] Creazione ambiente virtuale...
python -m venv .venv
if errorlevel 1 ( echo ERRORE creazione ambiente. & pause & exit /b 1 )

echo  [2/2] Installazione librerie ^(puo' richiedere qualche minuto^)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 ( echo ERRORE installazione librerie. & pause & exit /b 1 )

echo.
echo  Fatto! Ora puoi avviare il programma con "Avvia Convertitore.bat".
echo.
pause
