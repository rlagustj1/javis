"""
ClassBoard - 수업 기록(Class Record) 서비스
클로바노트 등 음성 텍스트를 받아 LLM (Gemma 3)을 이용해 요약, 시각화(Mermaid), 강조사항 추출
"""
import os
import aiohttp
from datetime import datetime
from db.database import get_db
from models.classboard_schemas import ClassRecordResponse
from config import LLM_SERVER_URL, LLM_MODEL

async def create_class_record(title: str, full_text: str) -> int:
    """새로운 수업 기록을 DB에 저장하고 ID를 반환 (초기 상태: 분석중)"""
    async with get_db() as db:
        now = datetime.now().isoformat()
        cursor = await db.execute(
            "INSERT INTO cb_class_records (title, full_text, created_at) VALUES (?, ?, ?)",
            (title, full_text, now)
        )
        await db.commit()
        return cursor.lastrowid

async def get_class_records() -> list[ClassRecordResponse]:
    """수업 기록 목록 조회"""
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM cb_class_records ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [
            ClassRecordResponse(
                id=r["id"], title=r["title"], summary=r["summary"],
                mermaid_graph=r["mermaid_graph"], highlights=r["highlights"],
                full_text=r["full_text"], status=r["status"], created_at=r["created_at"]
            )
            for r in rows
        ]

async def get_class_record(record_id: int) -> ClassRecordResponse | None:
    """단일 수업 기록 상세 조회"""
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM cb_class_records WHERE id = ?", (record_id,))
        r = await cursor.fetchone()
        if not r:
            return None
        return ClassRecordResponse(
            id=r["id"], title=r["title"], summary=r["summary"],
            mermaid_graph=r["mermaid_graph"], highlights=r["highlights"],
            full_text=r["full_text"], status=r["status"], created_at=r["created_at"]
        )

async def delete_class_record(record_id: int) -> bool:
    """수업 기록 삭제"""
    async with get_db() as db:
        cursor = await db.execute("DELETE FROM cb_class_records WHERE id = ?", (record_id,))
        await db.commit()
        return cursor.rowcount > 0

# ── 백그라운드 LLM 분석 작업 ────────────────────────────────────

async def _call_llm(prompt: str) -> str:
    """Ollama API(또는 javis LLM Server) 호출 래퍼"""
    payload = {
        "model": LLM_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{LLM_SERVER_URL}/api/chat", json=payload, timeout=aiohttp.ClientTimeout(total=120)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("message", {}).get("content", "").strip()
                return f"Error: LLM returned status {resp.status}"
    except Exception as e:
        return f"Error connecting to LLM: {str(e)}"

async def process_class_record_bg(record_id: int, full_text: str):
    """
    백그라운드에서 실행될 분석 작업.
    1. 요약 추출
    2. 핵심 강조 사항 추출
    3. Mermaid 문법 마인드맵 시각화 데이터 생성
    """
    # 1. 문서 요약
    summary_prompt = f"다음 수업 녹취록 전문을 3~5문장으로 아주 간결하고 명확하게 요약해줘.\n\n[수업 전문]\n{full_text}"
    summary_result = await _call_llm(summary_prompt)

    # 2. 핵심 사항 추출
    highlight_prompt = f"다음 수업 전문에서 시험 출제 가능성이 높은 강조 포인트 3가지를 정리해줘.\n\n[수업 전문]\n{full_text}"
    highlight_result = await _call_llm(highlight_prompt)

    # 3. Mermaid 그래프 생성
    mermaid_prompt = (
        "다음 내용 바탕으로 주요 개념에 대한 마인드맵을 'Mermaid' graph TD 형식으로만 작성해줘.\n"
        "다른 설명은 빼고 Mermaid 코드만 줘.\n\n"
        f"내용:\n{full_text}"
    )
    unprocessed_mermaid = await _call_llm(mermaid_prompt)
    mermaid_result = unprocessed_mermaid.replace("```mermaid", "").replace("```", "").strip()

    status = "완료"
    if "Error" in summary_result or "Error" in highlight_result or "Error" in mermaid_result:
        status = "에러발생"

    async with get_db() as db:
        await db.execute(
            """UPDATE cb_class_records 
               SET summary = ?, mermaid_graph = ?, highlights = ?, status = ?
               WHERE id = ?""",
            (summary_result, mermaid_result, highlight_result, status, record_id)
        )
        await db.commit()
