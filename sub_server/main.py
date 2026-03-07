"""
Distributed AI Assistant - Sub Server
FastAPI 메인 엔트리포인트
"""
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# 모듈 경로 추가
sys.path.insert(0, str(Path(__file__).resolve().parent))

from db.database import init_db
from routers import status, files, schedule, search, send, notion
from routers.classboard import auth, events, class_records, materials, exams, announcements


@asynccontextmanager
async def lifespan(app: FastAPI):
    """서버 시작/종료 시 실행되는 이벤트 핸들러"""
    # 시작: DB 초기화
    await init_db()
    print("✅ JAVIS Sub Server 가동 완료")
    print(f"📁 Storage: {Path(__file__).resolve().parent / 'storage'}")
    print("🏫 ClassBoard: /classboard/")
    yield
    # 종료
    print("🛑 JAVIS Sub Server 종료")


app = FastAPI(
    title="JAVIS Sub Server",
    description="Distributed AI Assistant - Execution & Storage Layer + ClassBoard",
    version="0.2.0",
    lifespan=lifespan,
)

# CORS 설정 (메인 랩탑 및 로컬 개발 환경에서의 접근 허용)
ALLOWED_ORIGINS = [
    "http://localhost:5173",         # Vite 로컬 개발 서버
    "http://localhost:8000",         # 프로덕션 (자기 자신, 포트 8000 기준)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# ── 기존 JAVIS 라우터 ────────────────────────────────────
app.include_router(status.router)
app.include_router(files.router)
app.include_router(schedule.router)
app.include_router(search.router)
app.include_router(send.router)
app.include_router(notion.router)

# ── ClassBoard 라우터 ────────────────────────────────────
app.include_router(events.router, prefix="/api/cb/events", tags=["ClassBoard Events"])
app.include_router(class_records.router, prefix="/api/cb/records", tags=["ClassBoard Records"])
app.include_router(materials.router, prefix="/api/cb/materials", tags=["ClassBoard Materials"])


@app.get("/", tags=["Root"])
async def root():
    return {
        "name": "JAVIS Sub Server",
        "version": "0.2.0",
        "description": "Distributed AI Assistant - Execution & Storage Layer + ClassBoard",
        "classboard": "/classboard/",
    }


# ── ClassBoard 프론트엔드 (React 빌드 파일 서빙) ─────────
_CLASSBOARD_DIST = Path(__file__).resolve().parent.parent / "classboard" / "dist"

if _CLASSBOARD_DIST.exists():
    # 정적 에셋 (JS, CSS, 이미지 등) - 프론트엔드가 /assets/xxx 로 요청함
    app.mount(
        "/classboard/assets",
        StaticFiles(directory=str(_CLASSBOARD_DIST / "assets")),
        name="classboard-assets",
    )
    # vite.config.js에서 base: '/classboard/' 로 설정했으므로 JS/CSS 요청은 /classboard/assets/... 로 들어옴.
    # 하지만 VITE_xxx.svg 같은 최상위 리소스는 종종 루트 경로(/)에 직접 맞물리는 경우가 있어서 추가 매핑.
    app.mount(
        "/assets",
        StaticFiles(directory=str(_CLASSBOARD_DIST / "assets")),
        name="root-assets",
    )

    @app.get("/classboard/{full_path:path}", tags=["ClassBoard Frontend"])
    async def classboard_spa(request: Request, full_path: str = ""):
        """SPA fallback - 모든 경로를 index.html로"""
        file_path = _CLASSBOARD_DIST / full_path
        if full_path and file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(_CLASSBOARD_DIST / "index.html"))
else:
    @app.get("/classboard", tags=["ClassBoard Frontend"])
    async def classboard_not_built():
        return {
            "message": "ClassBoard 프론트엔드가 아직 빌드되지 않았습니다.",
            "hint": "cd classboard && npm run build",
        }


if __name__ == "__main__":
    import uvicorn
    from config import SERVER_HOST, SERVER_PORT

    uvicorn.run(
        "main:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=True,
    )

