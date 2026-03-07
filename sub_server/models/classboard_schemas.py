"""
ClassBoard - Pydantic Models
우리반 통합 관리 웹사이트 전용 스키마
"""
from typing import Optional
from pydantic import BaseModel, Field


# ── 인증 ──────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    email: str = Field(..., description="이메일")
    password: str = Field(..., min_length=4, description="비밀번호")
    name: str = Field(..., description="이름")


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    success: bool = True
    access_token: str
    token_type: str = "bearer"
    user: "UserInfo"


class UserInfo(BaseModel):
    id: int
    email: str
    name: str
    role: str


# ── 이벤트 (캘린더) ───────────────────────────────────────
class EventCreate(BaseModel):
    title: str = Field(..., description="일정 제목")
    description: str = Field("", description="설명")
    category: str = Field("기타", description="카테고리: 학사일정/수행평가/시험일정/보고서마감/기타")
    start_date: str = Field(..., description="시작일 (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="종료일 (YYYY-MM-DD)")


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    start_date: str
    end_date: Optional[str]
    created_by: Optional[int]
    created_at: str


class EventListResponse(BaseModel):
    success: bool = True
    events: list[EventResponse] = []


# ==========================================
# 4. 수업 기록 (Class Records)
# ==========================================
class ClassRecordBase(BaseModel):
    title: str

class ClassRecordRequest(ClassRecordBase):
    full_text: str

class ClassRecordResponse(ClassRecordBase):
    id: int
    summary: Optional[str] = None
    mermaid_graph: Optional[str] = None
    highlights: Optional[str] = None
    full_text: str
    status: str
    created_at: str

    class Config:
        from_attributes = True


# ── 자료실 ────────────────────────────────────────────────
class MaterialResponse(BaseModel):
    id: int
    subject: str
    file_name: str
    uploaded_by: Optional[int]
    uploaded_at: str


class MaterialListResponse(BaseModel):
    success: bool = True
    materials: list[MaterialResponse] = []


# ── 시험 D-Day ────────────────────────────────────────────
class ExamCreate(BaseModel):
    exam_type: str = Field(..., description="시험 유형: 중간고사/기말고사/수능")
    exam_date: str = Field(..., description="시험 날짜 (YYYY-MM-DD)")
    title: str = Field("", description="시험 제목")


class ExamUpdate(BaseModel):
    exam_type: Optional[str] = None
    exam_date: Optional[str] = None
    title: Optional[str] = None


class ExamResponse(BaseModel):
    id: int
    exam_type: str
    exam_date: str
    title: str
    d_day: int = 0


class ExamListResponse(BaseModel):
    success: bool = True
    exams: list[ExamResponse] = []


# ── 공지사항 ──────────────────────────────────────────────
class AnnouncementCreate(BaseModel):
    title: str = Field(..., description="공지 제목")
    content: str = Field(..., description="공지 내용")
    priority: str = Field("normal", description="중요도: normal/urgent")
    expires_at: Optional[str] = Field(None, description="만료일 (YYYY-MM-DD)")


class AnnouncementUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    priority: Optional[str] = None
    expires_at: Optional[str] = None


class AnnouncementResponse(BaseModel):
    id: int
    title: str
    content: str
    priority: str
    created_by: Optional[int]
    expires_at: Optional[str]
    created_at: str


class AnnouncementListResponse(BaseModel):
    success: bool = True
    announcements: list[AnnouncementResponse] = []
