"""
Distributed AI Assistant - Sub Server Configuration
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# .env 로드
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

_BASE_DIR = Path(__file__).resolve().parent

# ── 서버 설정 ──────────────────────────────────────────────
SERVER_HOST = os.getenv("SUB_SERVER_HOST") or "127.0.0.1"
SERVER_PORT = int(os.getenv("SUB_SERVER_PORT") or "8000")

# ── LLM 통신 설정 ──────────────────────────────────────────
LLM_SERVER_URL = os.getenv("LLM_SERVER_URL") or "http://localhost:11434"
LLM_MODEL = os.getenv("LLM_MODEL") or "gemma3:4b"  # 텍스트 처리를 위한 LLM 종류 지정

# ── 파일 저장소 ────────────────────────────────────────────
STORAGE_ROOT = Path(os.getenv("STORAGE_ROOT") or str(_BASE_DIR / "storage"))
STORAGE_ROOT.mkdir(parents=True, exist_ok=True)

# ── 데이터베이스 ───────────────────────────────────────────
DB_PATH = Path(os.getenv("DB_PATH") or str(_BASE_DIR / "db" / "javis.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# ── 웹 검색 ───────────────────────────────────────────────
SEARCH_MAX_RESULTS = int(os.getenv("SEARCH_MAX_RESULTS") or "5")

# ── 파일 전송 ─────────────────────────────────────────────
SEND_METHOD = os.getenv("SEND_METHOD") or "local_copy"  # local_copy | kakao | scp
SEND_TARGET_DIR = os.getenv("SEND_TARGET_DIR") or ""

