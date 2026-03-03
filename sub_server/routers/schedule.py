"""
일정 관리 라우터
POST /add_schedule, GET /get_schedule, GET /get_reminders, DELETE /delete_schedule/{id}
"""
from fastapi import APIRouter, HTTPException, Path
from models.schemas import (
    ScheduleAddRequest, ScheduleAddResponse,
    ScheduleListResponse,
    ReminderListResponse,
    BaseResponse,
)
from services.schedule_service import add_schedule, get_schedules, get_reminders, delete_schedule

router = APIRouter(tags=["Schedule"])


@router.post("/add_schedule", response_model=ScheduleAddResponse)
async def api_add_schedule(req: ScheduleAddRequest):
    """일정을 추가한다."""
    try:
        result = await add_schedule(req.title, req.due_date, req.description)
        return ScheduleAddResponse(id=result["id"], title=result["title"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get_schedule", response_model=ScheduleListResponse)
async def api_get_schedule():
    """모든 일정을 조회한다."""
    try:
        schedules = await get_schedules()
        return ScheduleListResponse(schedules=schedules)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get_reminders", response_model=ReminderListResponse)
async def api_get_reminders():
    """리마인드 대상 일정을 조회한다 (D-7, D-3, D-1)."""
    try:
        reminders = await get_reminders()
        return ReminderListResponse(reminders=reminders)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete_schedule/{schedule_id}", response_model=BaseResponse)
async def api_delete_schedule(schedule_id: int = Path(..., description="삭제할 일정 ID")):
    """일정을 삭제한다."""
    try:
        deleted = await delete_schedule(schedule_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
        return BaseResponse(message="일정 삭제 완료")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
