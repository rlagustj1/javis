@echo off
title JAVIS LLM Server
color 0E
echo ==================================================
echo       JAVIS LLM 추론 서버 시작 (가상환경)
echo ==================================================
echo.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
    echo [가상환경 활성화 성공]
) else (
    echo [경고] 가상환경 venv 를 찾을 수 없습니다! 전역 Python 환경을 사용합니다.
)
echo.
echo LLM 서버 디렉토리로 이동...
cd llm_server
echo.
echo FastAPI LLM 서버를 구동합니다...
python server.py
pause
