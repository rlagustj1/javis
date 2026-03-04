"""
ClassBoard - 이벤트(캘린더) 라우터
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from models.classboard_schemas import (
    EventCreate, EventUpdate, EventResponse, EventListResponse, UserInfo,
)
from services.event_service import create_event, get_events, get_event, update_event, delete_event
from services.auth_service import require_admin, get_current_user

router = APIRouter(prefix="/api/cb/events", tags=["ClassBoard Events"])


@router.get("", response_model=EventListResponse)
async def api_get_events(category: str | None = Query(None, description="카테고리 필터")):
    """모든 일정 조회 (로그인 불필요)"""
    events = await get_events(category)
    return EventListResponse(events=events)


@router.get("/{event_id}", response_model=EventResponse)
async def api_get_event(event_id: int):
    """단일 일정 조회"""
    event = await get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    return event


@router.post("", response_model=EventResponse)
async def api_create_event(req: EventCreate, user: UserInfo = Depends(require_admin)):
    """일정 추가 (관리자 전용)"""
    return await create_event(
        title=req.title, description=req.description,
        category=req.category, start_date=req.start_date,
        end_date=req.end_date, user_id=user.id,
    )


@router.put("/{event_id}")
async def api_update_event(event_id: int, req: EventUpdate, user: UserInfo = Depends(require_admin)):
    """일정 수정 (관리자 전용)"""
    updated = await update_event(
        event_id, title=req.title, description=req.description,
        category=req.category, start_date=req.start_date, end_date=req.end_date,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    return {"success": True, "message": "일정이 수정되었습니다."}


@router.delete("/{event_id}")
async def api_delete_event(event_id: int, user: UserInfo = Depends(require_admin)):
    """일정 삭제 (관리자 전용)"""
    deleted = await delete_event(event_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    return {"success": True, "message": "일정이 삭제되었습니다."}
