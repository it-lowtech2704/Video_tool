@echo off
cd /d "%~dp0"
title XAC THUC TOKEN YOUTUBE
color 0A

echo ======================================================================
echo       XAC THUC LAI TOKEN DANG VIDEO YOUTUBE SHORTS
echo ======================================================================
echo.

set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

set PY=python
if exist "C:\Program Files\Python314\python.exe" set PY="C:\Program Files\Python314\python.exe"

%PY% auth_youtube.py

echo.
echo ======================================================================
echo Nhan phim bat ky de dong cua so...
pause >nul
