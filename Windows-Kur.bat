@echo off
chcp 65001 >nul
echo acik-hukuk kurulumu basliyor...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kurulum\windows.ps1"
echo.
pause
