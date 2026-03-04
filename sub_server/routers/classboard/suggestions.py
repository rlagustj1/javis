"""
ClassBoard - 익명 건의함 라우터
"""
from fastapi import APIRouter, HTTPException, Depends
from models.classboard_schemas import (
    SuggestionCreate, SuggestionStatusUpdate,
    SuggestionResponse, SuggestionListResponse, UserInfo,
)
from services.suggestion_service import (
    create_suggestion, get_suggestions, update_suggestion_status, delete_suggestion,
)
from services.auth_service import require_admin

router = APIRouter(prefix="/api/cb/suggestions", tags=["ClassBoard Suggestions"])


@router.post("", response_model=SuggestionResponse)
async def api_create_suggestion(req: SuggestionCreate):
    """익명 건의 작성 (로그인 불필요 - 완전 익명)"""
    return await create_suggestion(req.content)


@router.get("", response_model=SuggestionListResponse)
async def api_get_suggestions(user: UserInfo = Depends(require_admin)):
    """건의 목록 조회 (관리자 전용)"""
    suggestions = await get_suggestions()
    return SuggestionListResponse(suggestions=suggestions)


@router.put("/{suggestion_id}/status")
async def api_update_status(
    suggestion_id: int,
    req: SuggestionStatusUpdate,
    user: UserInfo = Depends(require_admin),
):
    """건의 상태 변경 (관리자 전용)"""
    if req.status not in ("pending", "reviewing", "done"):
        raise HTTPException(status_code=400, detail="유효하지 않은 상태입니다.")
    updated = await update_suggestion_status(suggestion_id, req.status)
    if not updated:
        raise HTTPException(status_code=404, detail="건의를 찾을 수 없습니다.")
    return {"success": True, "message": f"상태가 '{req.status}'로 변경되었습니다."}


@router.delete("/{suggestion_id}")
async def api_delete_suggestion(suggestion_id: int, user: UserInfo = Depends(require_admin)):
    """건의 삭제 (관리자 전용)"""
    deleted = await delete_suggestion(suggestion_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="건의를 찾을 수 없습니다.")
    return {"success": True, "message": "건의가 삭제되었습니다."}
