"""
ClassBoard - 공지사항 서비스
"""
from datetime import datetime, date
from db.database import get_db
from models.classboard_schemas import AnnouncementResponse


async def create_announcement(title: str, content: str, priority: str,
                              expires_at: str | None, user_id: int) -> AnnouncementResponse:
    async with get_db() as db:
        now = datetime.now().isoformat()
        cursor = await db.execute(
            """INSERT INTO cb_announcements (title, content, priority, created_by, expires_at, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (title, content, priority, user_id, expires_at, now),
        )
        await db.commit()
        return AnnouncementResponse(
            id=cursor.lastrowid, title=title, content=content,
            priority=priority, created_by=user_id,
            expires_at=expires_at, created_at=now,
        )


async def get_announcements(include_expired: bool = False) -> list[AnnouncementResponse]:
    async with get_db() as db:
        if include_expired:
            cursor = await db.execute(
                "SELECT * FROM cb_announcements ORDER BY created_at DESC"
            )
        else:
            today = date.today().isoformat()
            cursor = await db.execute(
                "SELECT * FROM cb_announcements WHERE expires_at IS NULL OR expires_at >= ? ORDER BY created_at DESC",
                (today,),
            )
        rows = await cursor.fetchall()
        return [
            AnnouncementResponse(
                id=r["id"], title=r["title"], content=r["content"],
                priority=r["priority"], created_by=r["created_by"],
                expires_at=r["expires_at"], created_at=r["created_at"],
            )
            for r in rows
        ]


ALLOWED_ANNOUNCEMENT_COLUMNS = {"title", "content", "priority", "expires_at"}

async def update_announcement(ann_id: int, **kwargs) -> bool:
    fields = {k: v for k, v in kwargs.items() if v is not None and k in ALLOWED_ANNOUNCEMENT_COLUMNS}
    if not fields:
        return False
    async with get_db() as db:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [ann_id]
        cursor = await db.execute(
            f"UPDATE cb_announcements SET {set_clause} WHERE id = ?", values
        )
        await db.commit()
        return cursor.rowcount > 0


async def delete_announcement(ann_id: int) -> bool:
    async with get_db() as db:
        cursor = await db.execute("DELETE FROM cb_announcements WHERE id = ?", (ann_id,))
        await db.commit()
        return cursor.rowcount > 0
