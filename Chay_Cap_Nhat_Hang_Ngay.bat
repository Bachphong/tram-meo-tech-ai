@echo off
chcp 65001 >nul
echo ========================================================
echo   TRAM MEO TECH ^& AI - CAP NHAT TU DONG HANG NGAY
echo ========================================================
set "PATH=%LOCALAPPDATA%\Microsoft\WinGet\Packages\Git.MinGit_Microsoft.Winget.Source_8wekyb3d8bbwe\cmd;C:\Program Files\GitHub CLI;%PATH%"
cd /d "%~dp0"

echo [1/2] Dang quet xu huong cong nghe moi ^& dong goi Web + Bai MXH...
python scripts\run_all.py

echo.
echo [2/2] Dang dong bo ban cap nhat len GitHub Pages...
git add .
git commit -m "Auto update daily trends & site" 2>nul
git push origin main

echo.
echo HOAN TAT! Website song tai: https://bachphong.github.io/tram-meo-tech-ai/
pause
