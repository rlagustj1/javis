@echo off
title JAVIS Sub Server
color 0B
echo ==================================================
echo         JAVIS 서브 서버 시작 (가상환경)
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
echo 서브 서버 디렉토리로 이동...
cd sub_server
echo.
echo 서버 프로세스를 구동합니다...
python main.py
pause
