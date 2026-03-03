"""
파일 전송 라우터
POST /send_file
"""
from fastapi import APIRouter, HTTPException
from models.schemas import SendFileRequest, SendFileResponse
from services.send_service import send_file

router = APIRouter(tags=["Send"])


@router.post("/send_file", response_model=SendFileResponse)
async def api_send_file(req: SendFileRequest):
    """파일을 지정된 대상으로 전송한다."""
    try:
        result = await send_file(req.path, req.target)
        return SendFileResponse(
            success=result["success"],
            message=result["message"],
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
