@echo off
chcp 65001 >nul
title CHROME VIDEO EXTENSION - LOCAL BRIDGE SERVER
color 0b

echo ==============================================================================
echo       KHOI DONG LOCAL SERVER CHO CHROME EXTENSION (FASTAPI :8000)
echo ==============================================================================
echo.
echo  [*] Dang kiem tra moi truong Python...

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo  [!] Khong tim thay Python! Vui long kiem tra lai PATH tren may.
    pause
    exit /b 1
)

echo  [*] Dang khoi chay Server tai http://127.0.0.1:8000 ...
echo  [*] Ban co the dong cua so nay bat ky luc nao khi khong dung Extension.
echo.
python server_extension.py

pause
