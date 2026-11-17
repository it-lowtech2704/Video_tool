# -*- coding: utf-8 -*-
# Setup Scheduled Task to check asset readiness daily at 08:00 AM (or on PC startup)

$taskName = "DailyKids_AssetHealthCheck"
$batPath = "D:\VIDEO\tool_video\CHAY_KIEM_TRA_KHO_ANH_AUTO.bat"
$workDir = "D:\VIDEO\tool_video"

$action = New-ScheduledTaskAction -Execute $batPath -WorkingDirectory $workDir
$trigger = New-ScheduledTaskTrigger -Daily -At 8:00AM
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null

$task = Get-ScheduledTask -TaskName $taskName
[PSCustomObject]@{
    TaskName = $task.TaskName
    State = $task.State
    StartWhenAvailable = $task.Settings.StartWhenAvailable
    Triggers = $task.Triggers.StartBoundary
} | Format-List
