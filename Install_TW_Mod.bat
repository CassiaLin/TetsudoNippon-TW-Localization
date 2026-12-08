@echo off
rem Keep this file ASCII only: cmd.exe mis-parses non-ASCII text in batch files.
setlocal
cd /d "%~dp0"

powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0setup\prepare_runtime.ps1" <nul
if errorlevel 1 goto nosetup

"%~dp0runtime\python.exe" -I -X utf8 "%~dp0tools\menu.py" %*
if errorlevel 1 pause
exit /b

:nosetup
echo.
echo Setup failed. Check your network connection and run this file again.
pause
exit /b 1
