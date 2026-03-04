"""
Notion 서비스
- Notion API를 통한 페이지 생성/읽기/목록 조회
- 서브컴에서 "실행"을 담당
"""
import os
import aiohttp
from typing import Optional
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")
NOTION_DEFAULT_PARENT_PAGE_ID = os.getenv("NOTION_DEFAULT_PARENT_PAGE_ID", "")
NOTION_API_URL = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"


def _headers() -> dict:
    """Notion API 요청 헤더"""
    return {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": NOTION_VERSION,
    }


def _markdown_to_notion_blocks(content: str) -> list[dict]:
    """
    마크다운 텍스트를 Notion 블록 배열로 변환한다.
    지원: heading_1(#), heading_2(##), heading_3(###), 
          bulleted_list_item(-), numbered_list_item(숫자.), 
          divider(---), paragraph
    """
    blocks = []
    lines = content.split("\n")
    
    for line in lines:
        stripped = line.strip()
        
        if not stripped:
            # 빈 줄 → 빈 paragraph
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {"rich_text": []}
            })
            continue
        
        # --- 구분선
        if stripped in ("---", "***", "___"):
            blocks.append({"object": "block", "type": "divider", "divider": {}})
            continue
        
        # ### Heading 3
        if stripped.startswith("### "):
            blocks.append({
                "object": "block",
                "type": "heading_3",
                "heading_3": {
                    "rich_text": [{"type": "text", "text": {"content": stripped[4:]}}]
                }
            })
            continue
        
        # ## Heading 2
        if stripped.startswith("## "):
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": stripped[3:]}}]
                }
            })
            continue
        
        # # Heading 1
        if stripped.startswith("# "):
            blocks.append({
                "object": "block",
                "type": "heading_1",
                "heading_1": {
                    "rich_text": [{"type": "text", "text": {"content": stripped[2:]}}]
                }
            })
            continue
        
        # - 불릿 리스트
        if stripped.startswith("- ") or stripped.startswith("* "):
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {
                    "rich_text": [{"type": "text", "text": {"content": stripped[2:]}}]
                }
            })
            continue
        
        # 1. 번호 리스트 (숫자로 시작하고 . 이 뒤따르는 경우)
        if len(stripped) > 2 and stripped[0].isdigit() and ". " in stripped[:5]:
            text_start = stripped.index(". ") + 2
            blocks.append({
                "object": "block",
                "type": "numbered_list_item",
                "numbered_list_item": {
                    "rich_text": [{"type": "text", "text": {"content": stripped[text_start:]}}]
                }
            })
            continue
        
        # 일반 문단
        # Notion rich_text는 최대 2000자 제한
        text_content = stripped
        rich_text_items = []
        while text_content:
            chunk = text_content[:2000]
            text_content = text_content[2000:]
            rich_text_items.append({"type": "text", "text": {"content": chunk}})
        
        blocks.append({
            "object": "block",
            "type": "paragraph",
            "paragraph": {"rich_text": rich_text_items}
        })
    
    return blocks


async def write_notion_page(
    title: str,
    content: str,
    parent_page_id: Optional[str] = None,
) -> dict:
    """
    Notion에 새 페이지를 생성한다.
    
    Args:
        title: 페이지 제목
        content: 마크다운 형식의 본문 내용
        parent_page_id: 상위 페이지 ID (없으면 기본값 사용)
    
    Returns:
        {"success": True, "page_id": "...", "url": "...", "title": "..."}
    """
    if not NOTION_API_KEY:
        return {"success": False, "error": "NOTION_API_KEY가 설정되지 않았습니다."}
    
    parent_id = parent_page_id or NOTION_DEFAULT_PARENT_PAGE_ID
    if not parent_id:
        return {"success": False, "error": "NOTION_DEFAULT_PARENT_PAGE_ID가 설정되지 않았습니다."}
    
    # 마크다운 → Notion 블록 변환
    blocks = _markdown_to_notion_blocks(content)
    
    # Notion API 최대 100블록 제한 → 100개씩 나눠 추가
    initial_blocks = blocks[:100]
    remaining_blocks = blocks[100:]
    
    payload = {
        "parent": {"page_id": parent_id},
        "properties": {
            "title": {
                "title": [{"type": "text", "text": {"content": title}}]
            }
        },
        "children": initial_blocks,
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            # 페이지 생성
            async with session.post(
                f"{NOTION_API_URL}/pages",
                headers=_headers(),
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                data = await resp.json()
                if resp.status != 200:
                    return {
                        "success": False,
                        "error": f"Notion API 오류 ({resp.status}): {data.get('message', str(data))}",
                    }
            
            page_id = data["id"]
            page_url = data["url"]
            
            # 100블록 초과 시 추가 블록 append
            while remaining_blocks:
                chunk = remaining_blocks[:100]
                remaining_blocks = remaining_blocks[100:]
                async with session.patch(
                    f"{NOTION_API_URL}/blocks/{page_id}/children",
                    headers=_headers(),
                    json={"children": chunk},
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as resp:
                    if resp.status != 200:
                        break  # 추가 블록 실패 시 무시 (본문은 이미 생성됨)
            
            return {
                "success": True,
                "page_id": page_id,
                "url": page_url,
                "title": title,
            }
    
    except Exception as e:
        return {"success": False, "error": f"Notion 연결 오류: {str(e)}"}


async def read_notion_page(page_id: str) -> dict:
    """
    Notion 페이지 내용을 읽는다.
    
    Args:
        page_id: Notion 페이지 ID
    
    Returns:
        {"success": True, "title": "...", "content": "...", "url": "..."}
    """
    if not NOTION_API_KEY:
        return {"success": False, "error": "NOTION_API_KEY가 설정되지 않았습니다."}
    
    try:
        async with aiohttp.ClientSession() as session:
            # 1. 페이지 메타데이터 조회
            async with session.get(
                f"{NOTION_API_URL}/pages/{page_id}",
                headers=_headers(),
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status != 200:
                    data = await resp.json()
                    return {"success": False, "error": f"페이지 조회 실패: {data.get('message', '')}"}
                page_data = await resp.json()
            
            # 제목 추출
            title_prop = page_data.get("properties", {}).get("title", {})
            title_items = title_prop.get("title", [])
            title = "".join(t.get("plain_text", "") for t in title_items) or "제목 없음"
            url = page_data.get("url", "")
            
            # 2. 블록(본문) 조회
            content_parts = []
            async with session.get(
                f"{NOTION_API_URL}/blocks/{page_id}/children?page_size=100",
                headers=_headers(),
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status == 200:
                    blocks_data = await resp.json()
                    for block in blocks_data.get("results", []):
                        block_type = block.get("type", "")
                        block_content = block.get(block_type, {})
                        rich_text = block_content.get("rich_text", [])
                        text = "".join(rt.get("plain_text", "") for rt in rich_text)
                        
                        if block_type == "heading_1":
                            content_parts.append(f"# {text}")
                        elif block_type == "heading_2":
                            content_parts.append(f"## {text}")
                        elif block_type == "heading_3":
                            content_parts.append(f"### {text}")
                        elif block_type == "bulleted_list_item":
                            content_parts.append(f"- {text}")
                        elif block_type == "numbered_list_item":
                            content_parts.append(f"1. {text}")
                        elif block_type == "divider":
                            content_parts.append("---")
                        elif text:
                            content_parts.append(text)
            
            return {
                "success": True,
                "title": title,
                "content": "\n".join(content_parts),
                "url": url,
            }
    
    except Exception as e:
        return {"success": False, "error": f"Notion 읽기 오류: {str(e)}"}


async def list_notion_pages(parent_page_id: Optional[str] = None, limit: int = 10) -> dict:
    """
    Notion에서 최근 페이지 목록을 조회한다.
    
    Args:
        parent_page_id: 상위 페이지 ID (없으면 기본값)
        limit: 최대 조회 수
    
    Returns:
        {"success": True, "pages": [{"id": ..., "title": ..., "url": ..., "created": ...}]}
    """
    if not NOTION_API_KEY:
        return {"success": False, "error": "NOTION_API_KEY가 설정되지 않았습니다."}
    
    parent_id = parent_page_id or NOTION_DEFAULT_PARENT_PAGE_ID
    if not parent_id:
        return {"success": False, "error": "NOTION_DEFAULT_PARENT_PAGE_ID가 설정되지 않았습니다."}
    
    try:
        async with aiohttp.ClientSession() as session:
            # 상위 페이지의 하위 블록(자식 페이지) 조회
            async with session.get(
                f"{NOTION_API_URL}/blocks/{parent_id}/children?page_size={limit}",
                headers=_headers(),
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status != 200:
                    data = await resp.json()
                    return {"success": False, "error": f"목록 조회 실패: {data.get('message', '')}"}
                data = await resp.json()
            
            pages = []
            for block in data.get("results", []):
                if block.get("type") == "child_page":
                    pages.append({
                        "id": block["id"],
                        "title": block.get("child_page", {}).get("title", "제목 없음"),
                        "created": block.get("created_time", ""),
                    })
            
            return {"success": True, "pages": pages}
    
    except Exception as e:
        return {"success": False, "error": f"Notion 목록 조회 오류: {str(e)}"}
