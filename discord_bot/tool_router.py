"""
JAVIS Tool Router
LLM이 반환한 JSON action을 파싱하여 서브 서버 API를 호출한다.
"""
import json
import re
import aiohttp
from typing import Optional


class ToolRouter:
    """LLM 응답에서 JSON action을 추출하고 서브 서버 API를 호출한다."""

    # action → (HTTP method, endpoint)
    ACTION_MAP = {
        "add_schedule":  ("POST", "/add_schedule"),
        "get_schedule":  ("GET",  "/get_schedule"),
        "get_reminders": ("GET",  "/get_reminders"),
        "write_file":    ("POST", "/write_file"),
        "read_file":     ("POST", "/read_file"),
        "list_files":    ("GET",  "/list_files"),
        "web_search":    ("POST", "/web_search"),
        "send_file":     ("POST", "/send_file"),
        "status":        ("GET",  "/status"),
        # Notion (서브컴 실행)
        "write_notion":  ("POST", "/write_notion"),
        "read_notion":   ("POST", "/read_notion"),
        "list_notion":   ("GET",  "/list_notion"),
    }

    def __init__(self, sub_server_url: str):
        self.sub_server_url = sub_server_url.rstrip("/")

    def extract_action(self, llm_response: str) -> Optional[dict]:
        """
        LLM 응답에서 JSON action 블록을 추출한다.
        """
        # 1. 마크다운 코드 블록 확인 (```json ... ```)
        code_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', llm_response, re.DOTALL)
        if code_block_match:
            try:
                data = json.loads(code_block_match.group(1))
                if "action" in data:
                    return data
            except json.JSONDecodeError:
                pass

        # 2. 코드 블록이 없는 경우, 가장 바깥쪽의 { } 블록을 찾음
        # (중첩된 중괄호를 처리하기 위해 더 넓은 패턴 사용)
        json_match = re.search(r'(\{.*"action".*\})', llm_response, re.DOTALL)
        if json_match:
            candidate = json_match.group(1)
            # 유효한 JSON이 될 때까지 뒤에서부터 중괄호를 닫아보며 시도 (범용성 확보)
            for i in range(len(candidate), 0, -1):
                if candidate[i-1] == '}':
                    try:
                        data = json.loads(candidate[:i])
                        if "action" in data:
                            return data
                    except json.JSONDecodeError:
                        continue
        return None

    async def execute(self, action_data: dict) -> dict:
        """
        action 데이터를 서브 서버 API로 실행한다.
        
        Returns:
            {"success": bool, "data": dict | None, "error": str | None}
        """
        action = action_data.get("action", "")
        params = action_data.get("parameters", {})

        if action not in self.ACTION_MAP:
            return {
                "success": False,
                "data": None,
                "error": f"알 수 없는 action: {action}",
            }

        method, endpoint = self.ACTION_MAP[action]
        url = f"{self.sub_server_url}{endpoint}"

        try:
            async with aiohttp.ClientSession() as session:
                if method == "GET":
                    # GET 파라미터는 쿼리스트링으로 전달
                    async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                        data = await resp.json()
                        return {"success": resp.status == 200, "data": data, "error": None}
                else:
                    async with session.post(url, json=params, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                        data = await resp.json()
                        return {"success": resp.status == 200, "data": data, "error": None}

        except aiohttp.ClientConnectorError:
            return {
                "success": False,
                "data": None,
                "error": "서브 서버에 연결할 수 없습니다. 서버 상태를 확인하세요.",
            }
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "error": f"Tool 실행 오류: {str(e)}",
            }

    async def process_llm_response(self, llm_response: str) -> Optional[dict]:
        """
        LLM 응답을 분석하여 action이 있으면 실행하고 결과를 반환한다.
        action이 없으면 None을 반환한다 (자연어 응답).
        """
        action_data = self.extract_action(llm_response)
        if action_data is None:
            return None

        result = await self.execute(action_data)
        return {
            "action": action_data.get("action"),
            "parameters": action_data.get("parameters", {}),
            "result": result,
        }
