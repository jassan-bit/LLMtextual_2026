@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
 python -B -X utf8 offline.py
) else (
 py -3 -B -X utf8 offline.py
)
if errorlevel 1 echo Comprueba Python 3.10 o posterior y cryptography en el mismo entorno del verificador anterior.
pause
