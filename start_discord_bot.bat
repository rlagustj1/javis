@echo off
title JAVIS Discord Bot
color 0A
echo ==================================================
echo       JAVIS 디스코드 봇 시작 (가상환경)
echo ==================================================
echo.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
    echo [가상환경 활성화 성공]
) else (
    echo [경고] 가상환경(venv)을 찾을 수 없습니다! 전역 Python 환경을 사용합니다.
)
echo.
echo 디스코드 봇 디렉토리로 이동...
cd discord_bot
echo.
echo 봇 프로세스를 구동합니다...
python bot.py
pause
