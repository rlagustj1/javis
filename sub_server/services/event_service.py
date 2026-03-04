"""
ClassBoard - 이벤트(캘린더) 서비스
"""
from datetime import datetime
from db.database import get_db
from models.classboard_schemas import EventResponse


async def create_event(title: str, description: str, category: str,
                       start_date: str, end_date: str | None, user_id: int) -> EventResponse:
    db = await get_db()
    try:
        now = datetime.now().isoformat()
        cursor = await db.execute(
            """INSERT INTO cb_events (title, description, category, start_date, end_date, created_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (title, description, category, start_date, end_date, user_id, now),
        )
        await db.commit()
        return EventResponse(
            id=cursor.lastrowid, title=title, description=description,
            category=category, start_date=start_date, end_date=end_date,
            created_by=user_id, created_at=now,
        )
    finally:
        await db.close()


async def get_events(category: str | None = None) -> list[EventResponse]:
    db = await get_db()
    try:
        if category:
            cursor = await db.execute(
                "SELECT * FROM cb_events WHERE category = ? ORDER BY start_date ASC", (category,)
            )
        else:
            cursor = await db.execute("SELECT * FROM cb_events ORDER BY start_date ASC")
        rows = await cursor.fetchall()
        return [
            EventResponse(
                id=r["id"], title=r["title"], description=r["description"],
                category=r["category"], start_date=r["start_date"],
                end_date=r["end_date"], created_by=r["created_by"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
    finally:
        await db.close()


async def get_event(event_id: int) -> EventResponse | None:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM cb_events WHERE id = ?", (event_id,))
        r = await cursor.fetchone()
        if not r:
            return None
        return EventResponse(
            id=r["id"], title=r["title"], description=r["description"],
            category=r["category"], start_date=r["start_date"],
            end_date=r["end_date"], created_by=r["created_by"],
            created_at=r["created_at"],
        )
    finally:
        await db.close()


async def update_event(event_id: int, **kwargs) -> bool:
    fields = {k: v for k, v in kwargs.items() if v is not None}
    if not fields:
        return False
    db = await get_db()
    try:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [event_id]
        cursor = await db.execute(
            f"UPDATE cb_events SET {set_clause} WHERE id = ?", values
        )
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()


async def delete_event(event_id: int) -> bool:
    db = await get_db()
    try:
        cursor = await db.execute("DELETE FROM cb_events WHERE id = ?", (event_id,))
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()
