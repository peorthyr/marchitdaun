@echo off
REM Crea il setup.exe a partire dalla build in dist\ConvertitoreMarkdown.
REM Prerequisiti: aver eseguito build_exe.bat e avere Inno Setup 6 installato
REM   (winget install JRSoftware.InnoSetup).

cd /d "%~dp0"

if not exist "dist\ConvertitoreMarkdown\ConvertitoreMarkdown.exe" (
    echo App non costruita. Esegui prima build_exe.bat
    pause
    exit /b 1
)

REM Cerca ISCC.exe nelle posizioni piu' comuni.
set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
    echo Inno Setup non trovato. Installalo con:
    echo    winget install JRSoftware.InnoSetup
    pause
    exit /b 1
)

"%ISCC%" "installer\marchitdaun.iss"
if errorlevel 1 ( echo ERRORE nella compilazione dell'installer. & pause & exit /b 1 )

echo.
echo Fatto! Installer in: installer\Output\
echo.
pause
