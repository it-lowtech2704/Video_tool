@echo off
chcp 65001 >nul
title TEST VIDEO KIEM THU TINH NANG MOI
echo ==============================================================================
echo    DANG RENDER VIDEO TEST KIEM THU (CEMENT MIXER & 7 BUTTERFLIES)
echo ==============================================================================
python "%~dp0render_test_video.py"
echo.
pause
