"""
Distributed AI Assistant - SQLite Database
"""
import aiosqlite
from contextlib import asynccontextmanager
from config import DB_PATH

DB_FILE = str(DB_PATH)


@asynccontextmanager
async def get_db():
    """데이터베이스 연결을 관리하는 context manager"""
    db = await aiosqlite.connect(DB_FILE)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()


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

        # ── ClassBoard 테이블 ──────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS cb_users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                email         TEXT    NOT NULL UNIQUE,
                password_hash TEXT    NOT NULL,
                name          TEXT    NOT NULL,
                role          TEXT    NOT NULL DEFAULT 'student',
                created_at    TEXT    NOT NULL
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS cb_events (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT    NOT NULL,
                description TEXT    DEFAULT '',
                category    TEXT    NOT NULL DEFAULT '기타',
                start_date  TEXT    NOT NULL,
                end_date    TEXT,
                created_by  INTEGER,
                created_at  TEXT    NOT NULL,
                FOREIGN KEY (created_by) REFERENCES cb_users(id)
            )
        """)

        # 4. 수업 기록함 (Class Records) 테이블 생성
        await db.execute('''
            CREATE TABLE IF NOT EXISTS cb_class_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                summary TEXT,
                mermaid_graph TEXT,
                highlights TEXT,
                full_text TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT '분석중',
                created_at TEXT NOT NULL
            )
        ''')

        await db.execute("""
            CREATE TABLE IF NOT EXISTS cb_materials (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                subject     TEXT    NOT NULL,
                file_name   TEXT    NOT NULL,
                file_path   TEXT    NOT NULL,
                uploaded_by INTEGER,
                uploaded_at TEXT    NOT NULL,
                FOREIGN KEY (uploaded_by) REFERENCES cb_users(id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS cb_exams (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_type TEXT    NOT NULL,
                exam_date TEXT    NOT NULL,
                title     TEXT    DEFAULT ''
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS cb_announcements (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT    NOT NULL,
                content    TEXT    NOT NULL,
                priority   TEXT    NOT NULL DEFAULT 'normal',
                created_by INTEGER,
                expires_at TEXT,
                created_at TEXT    NOT NULL,
                FOREIGN KEY (created_by) REFERENCES cb_users(id)
            )
        """)

        await db.commit()
