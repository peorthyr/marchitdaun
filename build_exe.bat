@echo off
REM Costruisce l'eseguibile in dist\ConvertitoreMarkdown\ usando PyInstaller.
REM Prerequisito: aver gia' eseguito Installa.bat (serve l'ambiente .venv).

cd /d "%~dp0"

if not exist ".venv\Scripts\pyinstaller.exe" (
    echo PyInstaller non trovato. Installalo con:
    echo    .venv\Scripts\python.exe -m pip install pyinstaller
    pause
    exit /b 1
)

echo Pulizia build precedenti...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo Costruzione eseguibile (puo' richiedere qualche minuto)...
".venv\Scripts\pyinstaller.exe" marchitdaun.spec --noconfirm
if errorlevel 1 ( echo ERRORE durante la build. & pause & exit /b 1 )

echo.
echo Fatto! Eseguibile in: dist\ConvertitoreMarkdown\ConvertitoreMarkdown.exe
echo.
pause
