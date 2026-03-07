"""
일정 관리 서비스
- 일정 CRUD
- 리마인드 대상 조회 (D-7, D-3, D-1)
"""
from datetime import datetime, date
from db.database import get_db
from models.schemas import ScheduleItem, ReminderItem


async def add_schedule(title: str, due_date: str, description: str = "") -> dict:
    """일정을 추가한다. schedules + cb_events 양쪽에 저장하여 웹에서도 보이게 한다."""
    async with get_db() as db:
        now = datetime.now().isoformat()

        # 1) 기존 schedules 테이블 (디스코드 봇 리마인드, 대시보드용)
        cursor = await db.execute(
            "INSERT INTO schedules (title, due_date, description, created_at) VALUES (?, ?, ?, ?)",
            (title, due_date, description, now),
        )
        schedule_id = cursor.lastrowid

        # 2) ClassBoard cb_events 테이블 (웹사이트 캘린더용)
        await db.execute(
            """INSERT INTO cb_events (title, description, category, start_date, end_date, created_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (title, description, "학사일정", due_date, None, None, now),
        )

        await db.commit()
        return {"id": schedule_id, "title": title}


async def get_schedules() -> list[ScheduleItem]:
    """모든 일정을 반환한다."""
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM schedules ORDER BY due_date ASC")
        rows = await cursor.fetchall()
        today = date.today()
        items = []
        for row in rows:
            try:
                due = date.fromisoformat(row["due_date"])
                d_day = (due - today).days
            except (ValueError, TypeError):
                print(f"⚠️ 잘못된 날짜 형식 발견 (ID {row['id']}): {row['due_date']}")
                d_day = 999  # 알 수 없는 날짜는 멀리 배치하거나 999로 처리
                
            items.append(ScheduleItem(
                id=row["id"],
                title=row["title"],
                due_date=row["due_date"],
                description=row["description"],
                created_at=row["created_at"],
                d_day=d_day,
            ))
        return items


async def get_reminders() -> list[ReminderItem]:
    """D-7, D-3, D-1에 해당하는 리마인드 대상을 반환한다."""
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM schedules ORDER BY due_date ASC")
        rows = await cursor.fetchall()
        today = date.today()
        reminders = []

        for row in rows:
            try:
                due = date.fromisoformat(row["due_date"])
                d_day = (due - today).days
            except (ValueError, TypeError):
                continue # 리마인드는 날짜가 정확해야 하므로 스킵

            # 이미 지난 일정은 건너뛴다
            if d_day < 0:
                continue

            # D-7, D-3, D-1 기준 확인 (더 급한 것부터 우선순위)
            urgency = None
            reminder_col = None

            if d_day <= 1:
                if not row["reminded_d1"]:
                    urgency = "urgent"
                    reminder_col = "reminded_d1"
                    # D-1을 보낼 때는 D-3, D-7도 보낸 것으로 표시하여 중복 방지
                    await db.execute("UPDATE schedules SET reminded_d3=1, reminded_d7=1 WHERE id=?", (row["id"],))
            elif d_day <= 3:
                if not row["reminded_d3"]:
                    urgency = "warning"
                    reminder_col = "reminded_d3"
                    # D-3을 보낼 때는 D-7도 보낸 것으로 표시
                    await db.execute("UPDATE schedules SET reminded_d7=1 WHERE id=?", (row["id"],))
            elif d_day <= 7:
                if not row["reminded_d7"]:
                    urgency = "normal"
                    reminder_col = "reminded_d7"

            if urgency:
                reminders.append(ReminderItem(
                    id=row["id"],
                    title=row["title"],
                    due_date=row["due_date"],
                    d_day=d_day,
                    urgency=urgency,
                ))
                # 현재 단계 알림 완료 표시 (안전한 명시적 쿼리 사용)
                if reminder_col == "reminded_d1":
                    await db.execute("UPDATE schedules SET reminded_d1 = 1 WHERE id = ?", (row["id"],))
                elif reminder_col == "reminded_d3":
                    await db.execute("UPDATE schedules SET reminded_d3 = 1 WHERE id = ?", (row["id"],))
                elif reminder_col == "reminded_d7":
                    await db.execute("UPDATE schedules SET reminded_d7 = 1 WHERE id = ?", (row["id"],))

        await db.commit()
        return reminders


async def delete_schedule(schedule_id: int) -> bool:
    """일정을 삭제한다. cb_events에서도 같은 제목의 일정을 제거한다."""
    async with get_db() as db:
        # 삭제 전에 제목을 조회하여 cb_events에서도 정리
        row = await db.execute("SELECT title, due_date FROM schedules WHERE id = ?", (schedule_id,))
        schedule = await row.fetchone()

        cursor = await db.execute("DELETE FROM schedules WHERE id = ?", (schedule_id,))

        # cb_events에서도 동일 제목+날짜 일정 삭제
        if schedule:
            await db.execute(
                "DELETE FROM cb_events WHERE title = ? AND start_date = ?",
                (schedule["title"], schedule["due_date"]),
            )

        await db.commit()
        return cursor.rowcount > 0

