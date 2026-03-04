"""
ClassBoard - 익명 건의함 서비스
"""
from datetime import datetime
from db.database import get_db
from models.classboard_schemas import SuggestionResponse


async def create_suggestion(content: str) -> SuggestionResponse:
    db = await get_db()
    try:
        now = datetime.now().isoformat()
        cursor = await db.execute(
            "INSERT INTO cb_suggestions (content, status, created_at) VALUES (?, 'pending', ?)",
            (content, now),
        )
        await db.commit()
        return SuggestionResponse(
            id=cursor.lastrowid, content=content, status="pending", created_at=now,
        )
    finally:
        await db.close()


async def get_suggestions() -> list[SuggestionResponse]:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM cb_suggestions ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [
            SuggestionResponse(
                id=r["id"], content=r["content"],
                status=r["status"], created_at=r["created_at"],
            )
            for r in rows
        ]
    finally:
        await db.close()


async def update_suggestion_status(suggestion_id: int, new_status: str) -> bool:
    db = await get_db()
    try:
        cursor = await db.execute(
            "UPDATE cb_suggestions SET status = ? WHERE id = ?",
            (new_status, suggestion_id),
        )
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()


async def delete_suggestion(suggestion_id: int) -> bool:
    db = await get_db()
    try:
        cursor = await db.execute("DELETE FROM cb_suggestions WHERE id = ?", (suggestion_id,))
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()
