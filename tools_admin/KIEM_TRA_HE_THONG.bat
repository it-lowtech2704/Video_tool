@echo off
cd /d "%~dp0"
title KIEM TRA HE THONG TU DONG SAN XUAT VIDEO
color 0E

echo ======================================================================
echo           KIEM TRA TRANG THAI HE THONG TU DONG HOA
echo ======================================================================
echo.

set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

python "%~dp0..\test_lab\test_gemini_key.py"

echo.
echo ----------------------------------------------------------------------
echo  KIEM TRA LICH HEN WINDOWS TASK SCHEDULER:
echo ----------------------------------------------------------------------
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t = Get-ScheduledTask -TaskName 'DailyKidsVideo_AutoRun' -ErrorAction SilentlyContinue; if ($t) { Write-Host '[OK] Task DailyKidsVideo_AutoRun da ton tai!' -ForegroundColor Green; Write-Host ('  - Trang thai: ' + $t.State); Write-Host ('  - Che do chay bu (StartWhenAvailable): ' + $t.Settings.StartWhenAvailable); Write-Host ('  - Gio chay ke tiep: ' + (Get-ScheduledTaskInfo -TaskName 'DailyKidsVideo_AutoRun').NextRunTime) } else { Write-Host '[!] Chua tim thay task DailyKidsVideo_AutoRun. Hay chay CAI_DAT_LICH_CHAY_BU.bat de cai dat!' -ForegroundColor Red }"

echo.
echo ======================================================================
pause
