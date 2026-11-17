@echo off
cd /d "%~dp0..\.."
title HE THONG SAN XUAT VIDEO NGUOI QUE (SMART THINKER)
color 0B
echo.
echo ======================================================================
echo    HE THONG SAN XUAT VIDEO NGUOI QUE THONG THAI (SMART THINKER)
echo ======================================================================
echo.
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

python tools_stickman\stickman_manager.py --list
echo.
echo [1] Render Video: Quy tac 5 giay (5_second_rule)
echo [2] Render Video: Hieu ung Dunning-Kruger (dunning_kruger_effect)
echo [3] Render Tat ca video nguoi que
echo [4] Thoat
echo.
set /p opt="Chon thao tac (1-4): "

if "%opt%"=="1" (
    python tools_stickman\stickman_manager.py --id 5_second_rule
) else if "%opt%"=="2" (
    python tools_stickman\stickman_manager.py --id dunning_kruger_effect
) else if "%opt%"=="3" (
    python tools_stickman\stickman_manager.py --all
) else (
    echo Tam biet!
    exit /b 0
)

echo.
echo [✓] Hoan tat! Video da duoc luu tai output\series_stickman\
pause
