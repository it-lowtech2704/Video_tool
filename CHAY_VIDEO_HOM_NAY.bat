@echo off
cd /d "%~dp0"
title HE THONG SAN XUAT VIDEO CHO BE
color 0B
echo.
echo ======================================================================
echo    HE THONG TU DONG SAN XUAT VIDEO CHO BE HANG NGAY
echo ======================================================================
echo    - Tu dong nhan dien chu de noi tiep: Rotation Scheduler
echo    - Tao hoat hinh song dong: Nhan vat chuyen dong, buoc di
echo    - Dong bo am thanh tieng Anh ban xu My, SFX va BGM
echo.
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

set PY=python
if exist "C:\Program Files\Python314\python.exe" set PY="C:\Program Files\Python314\python.exe"

%PY% kids_series_manager.py %*

set EXIT_CODE=%ERRORLEVEL%
echo.
echo ======================================================================
echo    HOAN TAT TIEN TRINH SAN XUAT - Exit Code: %EXIT_CODE%
echo ======================================================================
echo.

if "%1"=="--scheduled" (
    echo [OK] Che do chay tu dong hen gio
    if %EXIT_CODE% EQU 0 (
        python -m core.shutdown_dialog 120
    ) else (
        echo [!] Tien trinh san xuat co loi (Exit code %EXIT_CODE%), bo qua tat may.
    )
) else (
    start "" "dashboard_kids_series.html"
    pause
)
