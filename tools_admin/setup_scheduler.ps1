# -*- coding: utf-8 -*-
# Setup Scheduled Task with Catch-up (StartWhenAvailable)

$taskName = "DailyKidsVideo_AutoRun"
$batPath = "D:\VIDEO\tool_video\CHAY_VIDEO_HOM_NAY.bat"
$workDir = "D:\VIDEO\tool_video"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   CAI DAT LICH TU DONG SAN XUAT VIDEO + CHAY BU KHI BAT MAY" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan

# 1. Hanh dong: Goi file BAT voi co --scheduled
$action = New-ScheduledTaskAction -Execute $batPath -Argument "--scheduled" -WorkingDirectory $workDir

# 2. Hen gio: Hang ngay luc 08:00 sang (Hoac chay bu ngay khi bat may neu lo gio)
$trigger = New-ScheduledTaskTrigger -Daily -At 8:00AM

# 3. Thiet lap dac biet:
# - StartWhenAvailable = True: Chay bu ngay sau khi may bat neu bi bo lo gio hen
# - AllowStartIfOnBatteries = True: Cho phep chay ke ca khi dang dung pin laptop
# - DontStopIfGoingOnBatteries = True: Khong dung neu rut sac
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 2)

# 4. Dang ky Task
try {
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
    Write-Host "`n[THANH CONG] Da dang ky thanh cong Task: $taskName" -ForegroundColor Green
    
    $check = Get-ScheduledTask -TaskName $taskName
    Write-Host "  - Ten Task       : $($check.TaskName)" -ForegroundColor White
    Write-Host "  - Trang thai     : $($check.State)" -ForegroundColor White
    Write-Host "  - Gio hen hang ngay: 08:00 AM" -ForegroundColor White
    Write-Host "  - Che do chay bu : DANG BAT (StartWhenAvailable = True)" -ForegroundColor Green
    Write-Host "  - Thao tac       : $batPath --scheduled" -ForegroundColor White
    Write-Host "`n[Luu y] Tu 06:00 den 22:59, he thong KHONG tat may de ban tiep tuc lam viec!" -ForegroundColor Cyan
} catch {
    Write-Host "`n[!] Loi khi dang ky task: $_" -ForegroundColor Red
}

Write-Host "======================================================================" -ForegroundColor Cyan
