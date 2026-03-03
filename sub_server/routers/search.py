"""
웹 검색 라우터
POST /web_search
"""
from fastapi import APIRouter, HTTPException
from models.schemas import SearchRequest, SearchResponse
from services.search_service import web_search

router = APIRouter(tags=["Search"])


@router.post("/web_search", response_model=SearchResponse)
async def api_web_search(req: SearchRequest):
    """DuckDuckGo 웹 검색을 수행한다."""
    try:
        results = await web_search(req.query, req.max_results)
        return SearchResponse(results=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
