"""
ClassBoard - 수업 기록 라우터
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from models.classboard_schemas import ClassRecordRequest, ClassRecordResponse
from services.auth_service import require_user, require_admin, UserInfo
from services import class_record_service

router = APIRouter()

@router.post("/", response_model=dict)
async def create_class_record(
    record_in: ClassRecordRequest,
    background_tasks: BackgroundTasks,
    admin: UserInfo = Depends(require_admin)
):
    """
    [Admin Only] 새로운 수업 기록 등록 시작 (비동기 분석 트리거)
    """
    try:
        record_id = await class_record_service.create_class_record(
            title=record_in.title,
            full_text=record_in.full_text
        )
        
        # 백그라운드 태스크로 긴 LLM 파이프라인(요약/시각화/강조) 실행
        background_tasks.add_task(
            class_record_service.process_class_record_bg,
            record_id,
            record_in.full_text
        )
        
        return {"success": True, "message": "분석을 시작합니다.", "id": record_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"수업 기록 생성 실패: {str(e)}")

@router.get("/", response_model=list[ClassRecordResponse])
async def get_class_records(user: UserInfo = Depends(require_user)):
    """
    수업 기록 목록 조회
    """
    try:
        return await class_record_service.get_class_records()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"목록 조회 실패: {str(e)}")

@router.get("/{record_id}", response_model=ClassRecordResponse)
async def get_class_record_detail(record_id: int, user: UserInfo = Depends(require_user)):
    """
    단일 수업 기록 상세 조회
    """
    record = await class_record_service.get_class_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="해당 수업 기록을 찾을 수 없습니다.")
    return record

@router.delete("/{record_id}", response_model=dict)
async def delete_class_record(record_id: int, admin: UserInfo = Depends(require_admin)):
    """
    [Admin Only] 수업 기록 삭제
    """
    success = await class_record_service.delete_class_record(record_id)
    if not success:
        raise HTTPException(status_code=404, detail="기록이 없거나 삭제에 실패했습니다.")
    return {"success": True, "message": "삭제 완료"}
