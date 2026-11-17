@echo off
cd /d "%~dp0"
title KIEM TRA KHO ANH 3D CHO CAC TAP TIEP THEO
color 0B

set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

python "%~dp0..\kiem_tra_kho_anh.py"

echo.
pause
