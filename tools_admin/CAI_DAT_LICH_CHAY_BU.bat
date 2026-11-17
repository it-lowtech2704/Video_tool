@echo off
cd /d "%~dp0"
title CAI DAT LICH HEN SAN XUAT VIDEO - CO CHAY BU KHI BAT MAY
color 0A

echo ======================================================================
echo    CAI DAT LICH TU DONG SAN XUAT VIDEO HANG NGAY (CHAY BU KHI BAT MAY)
echo ======================================================================
echo.
echo  - Gio hen: 08:00 sang moi ngay
echo  - Tinh nang chay bu: BAT (StartWhenAvailable = True)
echo    ^> Neu 8h sang tat may, khi ban bat may len vao bat ky gio nao,
echo      Windows se tu dong chay bu de san xuat video ngay lap tuc!
echo  - An toan ban ngay: Tu 06:00 den 22:59 may se KHONG tu tat.
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_scheduler.ps1"

echo.
pause
