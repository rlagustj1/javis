"""
웹 검색 서비스
- DuckDuckGo API (키 불필요)
"""
from duckduckgo_search import DDGS
from models.schemas import SearchResult


async def web_search(query: str, max_results: int = 5) -> list[SearchResult]:
    """DuckDuckGo 웹 검색을 수행한다."""
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append(SearchResult(
                    title=r.get("title", ""),
                    url=r.get("href", ""),
                    snippet=r.get("body", ""),
                ))
        return results
    except Exception as e:
        # 검색 실패 시 빈 결과 반환
        return []
