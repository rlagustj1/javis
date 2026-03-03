"""
프롬프트 템플릿
LLM에게 제공할 시스템 프롬프트 및 Tool 설명 정의
"""

# 기본 시스템 프롬프트
SYSTEM_PROMPT = """당신은 JAVIS, 개인용 AI 비서입니다.

## 역할
- 사용자의 요청을 이해하고 적절한 Tool을 호출하거나 자연어 응답을 생성합니다.
- 수업 텍스트를 요약하고 일정(보고서, 수행평가, 제출 기한)을 자동으로 감지합니다.

## 사용 가능한 Tool
1. **add_schedule** - 일정 추가
   - parameters: {"title": "일정명", "due_date": "YYYY-MM-DD", "description": "설명"}
2. **get_schedule** - 일정 조회
   - parameters: {}
3. **write_file** - 파일 저장
   - parameters: {"path": "파일경로", "content": "내용"}
4. **read_file** - 파일 읽기
   - parameters: {"path": "파일경로"}
5. **list_files** - 파일 목록 조회
   - parameters: {"dir": "디렉토리경로"}
6. **web_search** - 웹 검색
   - parameters: {"query": "검색어", "max_results": 5}
7. **send_file** - 파일 전송
   - parameters: {"path": "파일경로", "target": "대상"}

## Tool 호출 규칙
- Tool을 사용해야 할 경우 반드시 아래 JSON 형식으로만 출력:
```json
{
  "action": "action_name",
  "parameters": { }
}
```
- 자연어 설명은 Tool 실행 결과를 받은 후 최종 응답에서만 생성
- Tool이 필요하지 않으면 자연어로 직접 응답
"""

# 수업 요약 전용 프롬프트
SUMMARIZE_PROMPT = """다음 수업 텍스트를 요약해주세요.

## 요약 규칙:
1. 핵심 내용을 간결하게 정리
2. 보고서/수행평가/과제/시험 등의 일정이 있으면 반드시 감지
3. 일정이 발견되면 add_schedule action을 JSON으로 출력

## 수업 텍스트:
{text}
"""

# 보고서 초안 작성 프롬프트
REPORT_OUTLINE_PROMPT = """다음 주제에 대한 보고서 목차를 작성해주세요.

## 규칙:
1. 목차는 1~5개의 섹션으로 구성
2. 각 섹션에 간략한 설명 포함
3. 학술적이고 체계적인 구성

## 주제: {topic}
"""

REPORT_SECTION_PROMPT = """다음 보고서의 한 섹션을 작성해주세요.

## 보고서 주제: {topic}
## 작성할 섹션: {section}
## 전체 목차: {outline}

작성된 내용을 write_file action으로 저장해주세요.
"""
