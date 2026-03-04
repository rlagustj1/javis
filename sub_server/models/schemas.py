"""
Distributed AI Assistant - Pydantic Models
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── 공통 응답 ──────────────────────────────────────────────
class BaseResponse(BaseModel):
    success: bool = True
    message: str = "ok"


# ── 파일 관련 ──────────────────────────────────────────────
class FileWriteRequest(BaseModel):
    path: str = Field(..., description="저장할 파일 경로 (STORAGE_ROOT 기준 상대 경로)")
    content: str = Field(..., description="파일 내용")


class FileWriteResponse(BaseResponse):
    path: str


class FileReadRequest(BaseModel):
    path: str = Field(..., description="읽을 파일 경로")


class FileReadResponse(BaseResponse):
    content: str = ""
    size: int = 0


class FileInfo(BaseModel):
    name: str
    path: str
    size: int
    is_dir: bool
    modified: str


class FileListResponse(BaseResponse):
    files: list[FileInfo] = []


# ── 일정 관련 ──────────────────────────────────────────────
class ScheduleAddRequest(BaseModel):
    title: str = Field(..., description="일정 제목")
    due_date: str = Field(..., description="마감일 (YYYY-MM-DD)")
    description: Optional[str] = Field("", description="설명")


class ScheduleItem(BaseModel):
    id: int
    title: str
    due_date: str
    description: str
    created_at: str
    d_day: int = 0  # D-day 계산 결과


class ScheduleListResponse(BaseResponse):
    schedules: list[ScheduleItem] = []


class ScheduleAddResponse(BaseResponse):
    id: int
    title: str


class ReminderItem(BaseModel):
    id: int
    title: str
    due_date: str
    d_day: int
    urgency: str  # "normal" | "warning" | "urgent"


class ReminderListResponse(BaseResponse):
    reminders: list[ReminderItem] = []


# ── 웹 검색 ───────────────────────────────────────────────
class SearchRequest(BaseModel):
    query: str = Field(..., description="검색 쿼리")
    max_results: int = Field(5, description="최대 결과 수")


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str


class SearchResponse(BaseResponse):
    results: list[SearchResult] = []


# ── 파일 전송 ─────────────────────────────────────────────
class SendFileRequest(BaseModel):
    path: str = Field(..., description="전송할 파일 경로")
    target: str = Field("default", description="전송 대상")


class SendFileResponse(BaseResponse):
    pass


# ── 상태 ──────────────────────────────────────────────────
class StatusResponse(BaseModel):
    status: str = "online"
    uptime_seconds: float = 0
    disk_total_gb: float = 0
    disk_free_gb: float = 0
    disk_usage_percent: float = 0


# ── Notion 관련 ────────────────────────────────────────────
class NotionWriteRequest(BaseModel):
    title: str = Field(..., description="페이지 제목")
    content: str = Field(..., description="마크다운 형식의 본문 내용")
    parent_page_id: Optional[str] = Field(None, description="상위 페이지 ID (없으면 기본값)")


class NotionWriteResponse(BaseResponse):
    page_id: str = ""
    url: str = ""
    title: str = ""


class NotionReadRequest(BaseModel):
    page_id: str = Field(..., description="읽을 Notion 페이지 ID")


class NotionReadResponse(BaseResponse):
    title: str = ""
    content: str = ""
    url: str = ""


class NotionPageItem(BaseModel):
    id: str
    title: str
    created: str = ""


class NotionListResponse(BaseResponse):
    pages: list[NotionPageItem] = []
