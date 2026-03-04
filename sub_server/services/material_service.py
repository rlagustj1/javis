"""
ClassBoard - 자료실 서비스
파일 업로드/다운로드/목록 관리
"""
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from db.database import get_db
from models.classboard_schemas import MaterialResponse

# .env 로드
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

MATERIAL_STORAGE = Path(
    os.getenv("CLASSBOARD_STORAGE_ROOT", str(Path(__file__).resolve().parent.parent / "storage" / "classboard"))
)
MATERIAL_STORAGE.mkdir(parents=True, exist_ok=True)

# 허용 확장자
ALLOWED_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".ppt", ".pptx",
    ".xls", ".xlsx", ".hwp", ".hwpx",
    ".txt", ".md", ".csv",
    ".png", ".jpg", ".jpeg", ".gif",
    ".zip", ".7z", ".rar",
}

SUBJECTS = ["수학", "영어", "물리", "생명과학", "국어", "사회", "기타"]


def _get_subject_dir(subject: str) -> Path:
    safe = subject if subject in SUBJECTS else "기타"
    d = MATERIAL_STORAGE / safe
    d.mkdir(parents=True, exist_ok=True)
    return d


async def save_material(subject: str, file_name: str, file_bytes: bytes, user_id: int) -> MaterialResponse:
    # 확장자 검증
    ext = Path(file_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"허용되지 않는 파일 형식입니다: {ext}")

    subject_dir = _get_subject_dir(subject)
    # 파일명 충돌 방지
    dest = subject_dir / file_name
    counter = 1
    while dest.exists():
        stem = Path(file_name).stem
        dest = subject_dir / f"{stem}_{counter}{ext}"
        counter += 1

    dest.write_bytes(file_bytes)

    db = await get_db()
    try:
        now = datetime.now().isoformat()
        cursor = await db.execute(
            "INSERT INTO cb_materials (subject, file_name, file_path, uploaded_by, uploaded_at) VALUES (?, ?, ?, ?, ?)",
            (subject, dest.name, str(dest), user_id, now),
        )
        await db.commit()
        return MaterialResponse(
            id=cursor.lastrowid, subject=subject, file_name=dest.name,
            uploaded_by=user_id, uploaded_at=now,
        )
    finally:
        await db.close()


async def get_materials(subject: str | None = None) -> list[MaterialResponse]:
    db = await get_db()
    try:
        if subject:
            cursor = await db.execute(
                "SELECT * FROM cb_materials WHERE subject = ? ORDER BY uploaded_at DESC", (subject,)
            )
        else:
            cursor = await db.execute("SELECT * FROM cb_materials ORDER BY uploaded_at DESC")
        rows = await cursor.fetchall()
        return [
            MaterialResponse(
                id=r["id"], subject=r["subject"], file_name=r["file_name"],
                uploaded_by=r["uploaded_by"], uploaded_at=r["uploaded_at"],
            )
            for r in rows
        ]
    finally:
        await db.close()


async def get_material_path(material_id: int) -> Path | None:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT file_path FROM cb_materials WHERE id = ?", (material_id,))
        row = await cursor.fetchone()
        if not row:
            return None
        p = Path(row["file_path"])
        return p if p.exists() else None
    finally:
        await db.close()


async def delete_material(material_id: int) -> bool:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT file_path FROM cb_materials WHERE id = ?", (material_id,))
        row = await cursor.fetchone()
        if not row:
            return False

        # 파일 삭제
        p = Path(row["file_path"])
        if p.exists():
            p.unlink()

        await db.execute("DELETE FROM cb_materials WHERE id = ?", (material_id,))
        await db.commit()
        return True
    finally:
        await db.close()
