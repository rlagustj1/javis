"""
Notion 라우터
POST /write_notion, POST /read_notion, GET /list_notion
서브컴에서 Notion "실행"을 담당
"""
from fastapi import APIRouter, HTTPException, Query
from models.schemas import (
    NotionWriteRequest, NotionWriteResponse,
    NotionReadRequest, NotionReadResponse,
    NotionListResponse,
)
from services.notion_service import write_notion_page, read_notion_page, list_notion_pages

router = APIRouter(tags=["Notion"])


@router.post("/write_notion", response_model=NotionWriteResponse)
async def api_write_notion(req: NotionWriteRequest):
    """Notion에 새 페이지(보고서)를 작성한다."""
    try:
        result = await write_notion_page(
            title=req.title,
            content=req.content,
            parent_page_id=req.parent_page_id,
        )
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "알 수 없는 오류"))
        return NotionWriteResponse(
            page_id=result["page_id"],
            url=result["url"],
            title=result["title"],
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/read_notion", response_model=NotionReadResponse)
async def api_read_notion(req: NotionReadRequest):
    """Notion 페이지 내용을 읽는다."""
    try:
        result = await read_notion_page(req.page_id)
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "알 수 없는 오류"))
        return NotionReadResponse(
            title=result["title"],
            content=result["content"],
            url=result["url"],
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list_notion", response_model=NotionListResponse)
async def api_list_notion(
    parent_page_id: str = Query("", description="상위 페이지 ID (비우면 기본값)"),
    limit: int = Query(10, description="최대 조회 수"),
):
    """Notion 페이지 목록을 조회한다."""
    try:
        result = await list_notion_pages(
            parent_page_id=parent_page_id or None,
            limit=limit,
        )
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "알 수 없는 오류"))
        return NotionListResponse(pages=result["pages"])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
