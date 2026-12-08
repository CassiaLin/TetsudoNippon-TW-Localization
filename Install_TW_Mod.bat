@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0setup\prepare_runtime.ps1" <nul
if errorlevel 1 goto nosetup
set "PY=%~dp0runtime\python.exe"
set EMPTY=0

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
rem 輸入來源中斷時結束，避免選單無限重複
if not defined CHOICE set /a EMPTY+=1
if defined CHOICE set EMPTY=0
if %EMPTY% GEQ 20 exit /b 1
if "%CHOICE%"=="1" goto install
if "%CHOICE%"=="2" "%PY%" -I -X utf8 twmod.py status %*
if "%CHOICE%"=="3" "%PY%" -I -X utf8 twmod.py restore %*
if "%CHOICE%"=="0" exit /b 0
goto menu

:install
echo 建置中，約需一到數分鐘...
"%PY%" -I -X utf8 twmod.py build %*
if errorlevel 1 goto failed
"%PY%" -I -X utf8 twmod.py install %*
if errorlevel 1 goto failed
echo 安裝完成。
goto menu

:failed
echo 操作失敗，請保留上方訊息。
pause
goto menu

:nosetup
echo 無法準備執行環境，請確認網路連線後再試一次。
pause
exit /b 1
