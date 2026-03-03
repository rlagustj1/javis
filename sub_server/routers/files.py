"""
파일 관리 라우터
POST /write_file, POST /read_file, GET /list_files
"""
from fastapi import APIRouter, HTTPException, Query
from models.schemas import (
    FileWriteRequest, FileWriteResponse,
    FileReadRequest, FileReadResponse,
    FileListResponse,
)
from services.file_service import write_file, read_file, list_files

router = APIRouter(tags=["Files"])


@router.post("/write_file", response_model=FileWriteResponse)
async def api_write_file(req: FileWriteRequest):
    """파일을 저장한다."""
    try:
        saved_path = await write_file(req.path, req.content)
        return FileWriteResponse(path=saved_path)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/read_file", response_model=FileReadResponse)
async def api_read_file(req: FileReadRequest):
    """파일 내용을 읽는다."""
    try:
        content, size = await read_file(req.path)
        return FileReadResponse(content=content, size=size)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list_files", response_model=FileListResponse)
async def api_list_files(dir: str = Query("", description="조회할 디렉토리 (상대 경로)")):
    """디렉토리 내 파일 목록을 반환한다."""
    try:
        files = await list_files(dir)
        return FileListResponse(files=files)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
