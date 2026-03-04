"""
ClassBoard - 공지사항 라우터
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from models.classboard_schemas import (
    AnnouncementCreate, AnnouncementUpdate,
    AnnouncementResponse, AnnouncementListResponse, UserInfo,
)
from services.announcement_service import (
    create_announcement, get_announcements, update_announcement, delete_announcement,
)
from services.auth_service import require_admin

router = APIRouter(prefix="/api/cb/announcements", tags=["ClassBoard Announcements"])


@router.get("", response_model=AnnouncementListResponse)
async def api_get_announcements(include_expired: bool = Query(False)):
    """공지사항 조회 (로그인 불필요)"""
    announcements = await get_announcements(include_expired)
    return AnnouncementListResponse(announcements=announcements)


@router.post("", response_model=AnnouncementResponse)
async def api_create_announcement(req: AnnouncementCreate, user: UserInfo = Depends(require_admin)):
    """공지사항 작성 (관리자 전용)"""
    return await create_announcement(
        title=req.title, content=req.content,
        priority=req.priority, expires_at=req.expires_at,
        user_id=user.id,
    )


@router.put("/{ann_id}")
async def api_update_announcement(ann_id: int, req: AnnouncementUpdate, user: UserInfo = Depends(require_admin)):
    """공지사항 수정 (관리자 전용)"""
    updated = await update_announcement(
        ann_id, title=req.title, content=req.content,
        priority=req.priority, expires_at=req.expires_at,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="공지를 찾을 수 없습니다.")
    return {"success": True, "message": "공지가 수정되었습니다."}


@router.delete("/{ann_id}")
async def api_delete_announcement(ann_id: int, user: UserInfo = Depends(require_admin)):
    """공지사항 삭제 (관리자 전용)"""
    deleted = await delete_announcement(ann_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="공지를 찾을 수 없습니다.")
    return {"success": True, "message": "공지가 삭제되었습니다."}
