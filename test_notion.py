import os
import asyncio
import aiohttp
from pathlib import Path
from dotenv import load_dotenv

# .env 로드
load_dotenv(Path(__file__).resolve().parent / ".env")

NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")
NOTION_DEFAULT_PARENT_PAGE_ID = os.getenv("NOTION_DEFAULT_PARENT_PAGE_ID", "")

async def test_notion_connection():
    if not NOTION_API_KEY:
        print("❌ NOTION_API_KEY가 .env 파일에 설정되지 않았습니다.")
        return
    
    if not NOTION_DEFAULT_PARENT_PAGE_ID:
        print("❌ NOTION_DEFAULT_PARENT_PAGE_ID가 .env 파일에 설정되지 않았습니다.")
        return

    print(f"🔍 Notion 연결 테스트 시작...")
    print(f"🔑 API Key (앞 5자리): {NOTION_API_KEY[:5]}...")
    print(f"📄 Parent Page ID: {NOTION_DEFAULT_PARENT_PAGE_ID}")

    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28",
    }

    try:
        async with aiohttp.ClientSession() as session:
            # 1. 상위 페이지 정보 조회 테스트
            url = f"https://api.notion.com/v1/pages/{NOTION_DEFAULT_PARENT_PAGE_ID}"
            async with session.get(url, headers=headers) as resp:
                data = await resp.json()
                if resp.status == 200:
                    print("✅ Notion API 연결 성공!")
                    title_data = data.get("properties", {}).get("title", {}).get("title", [])
                    title = "".join(t.get("plain_text", "") for t in title_data)
                    print(f"📖 연결된 페이지 제목: {title}")
                else:
                    print(f"❌ Notion API 연결 실패 (상태 코드: {resp.status})")
                    print(f"📝 오류 메시지: {data.get('message', '정보 없음')}")
                    if resp.status == 401:
                        print("💡 팁: API 키(Integration Token)가 올바른지 확인하세요.")
                    elif resp.status == 404:
                        print("💡 팁: 페이지 ID가 정확한지, 그리고 해당 페이지에 '연결(Connection)'을 추가했는지 확인하세요.")

            # 2. 테스트 페이지 생성 시도
            print("\n📝 테스트 페이지 생성을 시도합니다...")
            create_url = "https://api.notion.com/v1/pages"
            payload = {
                "parent": {"page_id": NOTION_DEFAULT_PARENT_PAGE_ID},
                "properties": {
                    "title": {
                        "title": [{"type": "text", "text": {"content": "JAVIS 연결 테스트"}}]
                    }
                },
                "children": [
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [{"type": "text", "text": {"content": "이 페이지는 JAVIS 연결 테스트를 위해 자동으로 생성되었습니다."}}]
                        }
                    }
                ]
            }
            async with session.post(create_url, headers=headers, json=payload) as resp:
                data = await resp.json()
                if resp.status == 200:
                    print("✅ 테스트 페이지 생성 성공!")
                    print(f"🔗 페이지 링크: {data.get('url')}")
                else:
                    print(f"❌ 테스트 페이지 생성 실패 (상태 코드: {resp.status})")
                    print(f"📝 오류 메시지: {data.get('message', '정보 없음')}")

    except Exception as e:
        print(f"🛑 테스트 중 예상치 못한 오류 발생: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_notion_connection())
