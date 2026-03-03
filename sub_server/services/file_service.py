"""
파일 관리 서비스
- 파일 쓰기, 읽기, 목록 조회
- Path traversal 방지
"""
import os
from pathlib import Path
from datetime import datetime
from config import STORAGE_ROOT
from models.schemas import FileInfo


def _safe_path(relative_path: str) -> Path:
    """STORAGE_ROOT 밖으로 나가지 못하도록 경로를 검증한다."""
    resolved = (STORAGE_ROOT / relative_path).resolve()
    if not str(resolved).startswith(str(STORAGE_ROOT.resolve())):
        raise PermissionError(f"접근 불가: {relative_path}")
    return resolved


async def write_file(relative_path: str, content: str) -> str:
    """파일을 STORAGE_ROOT 아래에 저장한다."""
    target = _safe_path(relative_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return str(target.relative_to(STORAGE_ROOT))


async def read_file(relative_path: str) -> tuple[str, int]:
    """파일 내용과 크기를 반환한다."""
    target = _safe_path(relative_path)
    if not target.exists():
        raise FileNotFoundError(f"파일 없음: {relative_path}")
    content = target.read_text(encoding="utf-8")
    return content, target.stat().st_size


async def list_files(directory: str = "") -> list[FileInfo]:
    """디렉토리 내 파일/폴더 목록을 반환한다."""
    target = _safe_path(directory) if directory else STORAGE_ROOT
    if not target.exists() or not target.is_dir():
        return []

    items: list[FileInfo] = []
    for entry in sorted(target.iterdir()):
        stat = entry.stat()
        items.append(FileInfo(
            name=entry.name,
            path=str(entry.relative_to(STORAGE_ROOT)),
            size=stat.st_size if entry.is_file() else 0,
            is_dir=entry.is_dir(),
            modified=datetime.fromtimestamp(stat.st_mtime).isoformat(),
        ))
    return items
