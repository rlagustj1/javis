"""
상태 확인 라우터
GET /status
"""
import time
import psutil
from fastapi import APIRouter
from models.schemas import StatusResponse

router = APIRouter(tags=["Status"])

_start_time = time.time()


@router.get("/status", response_model=StatusResponse)
async def get_status():
    """서버 상태, 업타임, 디스크 정보를 반환한다."""
    disk = psutil.disk_usage("/")
    return StatusResponse(
        status="online",
        uptime_seconds=round(time.time() - _start_time, 1),
        disk_total_gb=round(disk.total / (1024 ** 3), 2),
        disk_free_gb=round(disk.free / (1024 ** 3), 2),
        disk_usage_percent=disk.percent,
    )
