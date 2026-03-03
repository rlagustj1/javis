"""
Distributed AI Assistant - SQLite Database
"""
import aiosqlite
from config import DB_PATH

DB_FILE = str(DB_PATH)


async def get_db() -> aiosqlite.Connection:
    """데이터베이스 연결을 반환한다."""
    db = await aiosqlite.connect(DB_FILE)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    """데이터베이스 테이블을 초기화한다."""
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT    NOT NULL,
                due_date    TEXT    NOT NULL,
                description TEXT    DEFAULT '',
                created_at  TEXT    NOT NULL,
                reminded_d7 INTEGER DEFAULT 0,
                reminded_d3 INTEGER DEFAULT 0,
                reminded_d1 INTEGER DEFAULT 0
            )
        """)
        await db.commit()
