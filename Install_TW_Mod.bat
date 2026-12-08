@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

:menu
echo.
echo ===== 鉄道にっぽん！限定特別版 繁體中文化 =====
echo  1. 安裝 / 更新中文化
echo  2. 查看狀態
echo  3. 解除安裝（還原原版）
echo  0. 離開
echo 請先關閉遊戲再操作。
set "CHOICE="
set /p CHOICE=請輸入選項：
if "%CHOICE%"=="1" goto install
if "%CHOICE%"=="2" "%PY%" -I -X utf8 twmod.py status
if "%CHOICE%"=="3" "%PY%" -I -X utf8 twmod.py restore
if "%CHOICE%"=="0" exit /b 0
goto menu

:install
"%PY%" -I -X utf8 twmod.py build
if errorlevel 1 goto failed
"%PY%" -I -X utf8 twmod.py install
if errorlevel 1 goto failed
goto menu

:failed
echo 操作失敗，請保留上方訊息。
pause
goto menu
