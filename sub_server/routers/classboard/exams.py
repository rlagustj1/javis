"""
ClassBoard - 시험 D-Day 라우터
"""
from fastapi import APIRouter, HTTPException, Depends
from models.classboard_schemas import (
    ExamCreate, ExamUpdate, ExamResponse, ExamListResponse, UserInfo,
)
from services.exam_service import create_exam, get_exams, update_exam, delete_exam
from services.auth_service import require_admin

router = APIRouter(prefix="/api/cb/exams", tags=["ClassBoard Exams"])


@router.get("", response_model=ExamListResponse)
async def api_get_exams():
    """시험 목록 조회 (로그인 불필요)"""
    exams = await get_exams()
    return ExamListResponse(exams=exams)


@router.post("", response_model=ExamResponse)
async def api_create_exam(req: ExamCreate, user: UserInfo = Depends(require_admin)):
    """시험 추가 (관리자 전용)"""
    return await create_exam(req.exam_type, req.exam_date, req.title)


@router.put("/{exam_id}")
async def api_update_exam(exam_id: int, req: ExamUpdate, user: UserInfo = Depends(require_admin)):
    """시험 수정 (관리자 전용)"""
    updated = await update_exam(
        exam_id, exam_type=req.exam_type,
        exam_date=req.exam_date, title=req.title,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="시험을 찾을 수 없습니다.")
    return {"success": True, "message": "시험이 수정되었습니다."}


@router.delete("/{exam_id}")
async def api_delete_exam(exam_id: int, user: UserInfo = Depends(require_admin)):
    """시험 삭제 (관리자 전용)"""
    deleted = await delete_exam(exam_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="시험을 찾을 수 없습니다.")
    return {"success": True, "message": "시험이 삭제되었습니다."}
