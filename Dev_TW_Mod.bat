@echo off
rem Developer mode. Keep this file ASCII only.
setlocal
cd /d "%~dp0"

powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0setup\prepare_runtime.ps1" <nul
if errorlevel 1 exit /b 1

if "%~1"=="" goto shell
"%~dp0runtime\python.exe" -I -X utf8 "%~dp0devtool.py" %*
exit /b %errorlevel%

:shell
"%~dp0runtime\python.exe" -I -X utf8 "%~dp0devtool.py"
echo.
echo Type: Dev_TW_Mod.bat extract
cmd /k
