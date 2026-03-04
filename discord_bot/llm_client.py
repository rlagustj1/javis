"""
LLM Client
로컬 LLM 서버 (Ollama 호환)에 HTTP 요청을 보낸다.
"""
import aiohttp
import json
from typing import Optional
from datetime import datetime


# LLM에게 제공할 시스템 프롬프트
SYSTEM_PROMPT = """당신은 JAVIS, 개인용 AI 비서입니다.

## 역할
- 사용자의 요청을 이해하고 적절한 Tool을 호출하거나 자연어 응답을 생성합니다.
- **중요**: 서버 상태, 일정 조회, 파일 관리 등은 **반드시** 관련 Tool을 호출하여 실제 데이터를 확인해야 합니다. 추측해서 대답하지 마십시오.

## 아키텍처 (공간 분업)
- 당신(LLM)은 **메인컴**에서 "생각"을 담당합니다.
- 실제 "실행" (보고서 작성, 파일 저장 등)은 **서브컴**이 수행합니다.
- 보고서 등의 문서 작성 요청 시, 내용을 직접 생성한 뒤 **write_notion** Tool로 서브컴에 Notion 작성을 지시하세요.

## 사용 가능한 Tool
1. **add_schedule** - 일정 추가
   - parameters: {"title": "일정명", "due_date": "YYYY-MM-DD", "description": "설명"}
2. **get_schedule** - 전체 일정 목록 조회
   - parameters: {}
3. **status** - 시스템(서브 서버) 상태 확인
   - parameters: {}
   - 사용자가 "상태 어때?", "서브컴 잘 켜져 있어?", "하드 용량 얼마나 남았어?" 라고 물으면 이 도구를 호출하세요.
4. **write_file** - 서브컴에 파일 저장
   - parameters: {"path": "파일경로", "content": "내용"}
5. **read_file** - 서브컴의 파일 읽기
   - parameters: {"path": "파일경로"}
6. **web_search** - 웹 검색
   - parameters: {"query": "검색어", "max_results": 5}
7. **send_file** - 파일 전송
   - parameters: {"path": "파일경로", "target": "대상"}
8. **write_notion** - Notion에 문서/보고서 작성 (서브컴이 실행)
   - parameters: {"title": "문서 제목", "content": "마크다운 형식의 본문 내용"}
   - 사용자가 "보고서 써줘", "문서 작성해줘", "정리해서 노션에 올려줘" 등을 요청하면 이 도구를 사용합니다.
   - content에는 당신이 생성한 보고서 전문을 마크다운 형식으로 작성하세요.
9. **read_notion** - Notion 페이지 읽기 (서브컴이 실행)
   - parameters: {"page_id": "페이지 ID"}
10. **list_notion** - Notion 페이지 목록 조회 (서브컴이 실행)
    - parameters: {}

## Tool 호출 규칙
- Tool을 사용해야 할 경우 **다른 텍스트 없이** 반드시 아래 JSON 형식만 출력하세요:
```json
{
  "action": "action_name",
  "parameters": { }
}
```
- Tool 실행 결과가 주어지면, 그 결과를 바탕으로 사용자에게 친절하게 대답하세요.
- 보고서/문서 작성 시: 내용을 충분히 작성한 뒤 write_notion으로 한번에 전송하세요.
"""


class LLMClient:
    """로컬 LLM 서버와 통신한다 (Ollama API 호환)."""

    def __init__(self, server_url: str, model: str = "gemma3:4b"):
        self.server_url = server_url.rstrip("/")
        self.model = model

    async def generate(
        self,
        user_message: str,
        context: Optional[str] = None,
        tool_result: Optional[dict] = None,
    ) -> str:
        """
        LLM에 메시지를 보내고 응답을 받는다.
        """
        now_dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + f"\n\n## 현재 시각\n- {now_dt}"},
        ]

        if context:
            messages.append({"role": "assistant", "content": context})

        if tool_result:
            # Tool 실행 결과를 포함한 후속 요청
            messages.append({"role": "user", "content": user_message})
            messages.append({
                "role": "user",
                "content": f"Tool 실행 결과:\n```json\n{json.dumps(tool_result, ensure_ascii=False, indent=2)}\n```\n\n위 결과를 바탕으로 사용자에게 자연어로 응답해주세요.",
            })
        else:
            messages.append({"role": "user", "content": user_message})

        # Ollama /api/chat 엔드포인트 사용
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
            },
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.server_url}/api/chat",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=120),
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("message", {}).get("content", "")
                    else:
                        error_text = await resp.text()
                        return f"⚠️ LLM 서버 오류 ({resp.status}): {error_text}"

        except aiohttp.ClientConnectorError:
            return "⚠️ LLM 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요."
        except Exception as e:
            return f"⚠️ LLM 오류: {str(e)}"

    async def summarize(self, text: str) -> str:
        """수업 텍스트를 요약한다."""
        prompt = f"""다음 수업 텍스트를 요약해주세요.

## 요약 규칙:
1. 핵심 내용을 간결하게 정리
2. 보고서/수행평가/과제/시험 등의 일정이 있으면 반드시 감지
3. 일정이 발견되면 add_schedule action을 JSON으로 출력

## 수업 텍스트:
{text}
"""
        return await self.generate(prompt)
