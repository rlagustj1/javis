"""
ClassBoard - 시험 D-Day 서비스
"""
from datetime import datetime, date
from db.database import get_db
from models.classboard_schemas import ExamResponse


async def create_exam(exam_type: str, exam_date: str, title: str = "") -> ExamResponse:
    async with get_db() as db:
        cursor = await db.execute(
            "INSERT INTO cb_exams (exam_type, exam_date, title) VALUES (?, ?, ?)",
            (exam_type, exam_date, title),
        )
        await db.commit()
        d_day = _calc_d_day(exam_date)
        return ExamResponse(
            id=cursor.lastrowid, exam_type=exam_type,
            exam_date=exam_date, title=title, d_day=d_day,
        )


async def get_exams() -> list[ExamResponse]:
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM cb_exams ORDER BY exam_date ASC")
        rows = await cursor.fetchall()
        return [
            ExamResponse(
                id=r["id"], exam_type=r["exam_type"],
                exam_date=r["exam_date"], title=r["title"],
                d_day=_calc_d_day(r["exam_date"]),
            )
            for r in rows
        ]


ALLOWED_EXAM_COLUMNS = {"exam_type", "exam_date", "title"}

async def update_exam(exam_id: int, **kwargs) -> bool:
    fields = {k: v for k, v in kwargs.items() if v is not None and k in ALLOWED_EXAM_COLUMNS}
    if not fields:
        return False
    async with get_db() as db:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [exam_id]
        cursor = await db.execute(
            f"UPDATE cb_exams SET {set_clause} WHERE id = ?", values
        )
        await db.commit()
        return cursor.rowcount > 0


async def delete_exam(exam_id: int) -> bool:
    async with get_db() as db:
        cursor = await db.execute("DELETE FROM cb_exams WHERE id = ?", (exam_id,))
        await db.commit()
        return cursor.rowcount > 0


def _calc_d_day(date_str: str) -> int:
    try:
        target = date.fromisoformat(date_str)
        return (target - date.today()).days
    except (ValueError, TypeError):
        return 9999
