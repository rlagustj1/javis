"""
Distributed AI Assistant - Sub Server
FastAPI 메인 엔트리포인트
"""
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 모듈 경로 추가
sys.path.insert(0, str(Path(__file__).resolve().parent))

from db.database import init_db
from routers import status, files, schedule, search, send, notion


@asynccontextmanager
async def lifespan(app: FastAPI):
    """서버 시작/종료 시 실행되는 이벤트 핸들러"""
    # 시작: DB 초기화
    await init_db()
    print("✅ JAVIS Sub Server 가동 완료")
    print(f"📁 Storage: {Path(__file__).resolve().parent / 'storage'}")
    yield
    # 종료
    print("🛑 JAVIS Sub Server 종료")


app = FastAPI(
    title="JAVIS Sub Server",
    description="Distributed AI Assistant - Execution & Storage Layer",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 설정 (메인 랩탑에서의 접근 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(status.router)
app.include_router(files.router)
app.include_router(schedule.router)
app.include_router(search.router)
app.include_router(send.router)
app.include_router(notion.router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "name": "JAVIS Sub Server",
        "version": "0.1.0",
        "description": "Distributed AI Assistant - Execution & Storage Layer",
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
