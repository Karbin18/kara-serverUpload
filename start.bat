@echo off
chcp 65001 >nul
echo.
echo ╔══════════════════════════════════════╗
echo ║     KARBIN AUTO-SIGN SYSTEM         ║
echo ╚══════════════════════════════════════╝
echo.

cd /d R:\zsign

REM ئایا تەنها یەک IPA؟
if "%1"=="" (
    echo 🚀 هەموو IPAکان Sign دەکات...
    python auto_sign.py
) else (
    echo 🎯 تەنها Sign دەکات: %1
    python auto_sign.py %1
)

echo.
echo ⬆️  Push بۆ GitHub...
cd /d C:\zsign\output
git add plist index.html data
git commit -m "update: %date% %time%"
git push

echo.
echo ✅ هەموو شت تەواوبوو!
echo.
pause