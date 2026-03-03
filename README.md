# JAVIS - Distributed AI Assistant

Discord 기반 분산 AI 비서 시스템

## 구조

```
[Discord Bot] → [LLM Server] → [Sub Server]
   인터페이스       추론 엔진       실행/저장
```

## 모듈

| 모듈 | 경로 | 역할 |
|------|------|------|
| Sub Server | `sub_server/` | 파일/일정/검색/전송 API (FastAPI) |
| Discord Bot | `discord_bot/` | UI + Tool Router + 리마인드 |
| LLM Server | `llm_server/` | 추론 엔진 (Gemma 2 / Ollama) |
| Utils | `utils/` | Wake-on-LAN 등 유틸리티 |

## 빠른 시작

### 1. 서브 서버 실행
```bash
cd sub_server
pip install -r requirements.txt
python main.py
```
→ http://localhost:8000/docs 에서 API 확인

### 2. LLM 준비 (택 1)

**방법 A: Ollama 사용 (권장)**
```bash
ollama pull gemma2
ollama serve
```

**방법 B: 직접 서버 실행**
```bash
cd llm_server
pip install -r requirements.txt
python server.py
```

### 3. Discord Bot 실행
```bash
# .env 파일에 DISCORD_TOKEN 설정 필수
cd discord_bot
pip install -r requirements.txt
python bot.py
```

## 명령어

| 명령어 | 설명 |
|--------|------|
| `!상태` | 서브 서버 상태 확인 |
| `!일정` | 일정 목록 조회 |
| `!요약 [텍스트]` | 텍스트 요약 + 일정 자동 감지 |
| `!검색 [쿼리]` | 웹 검색 |
| `@JAVIS [메시지]` | 자유 대화 (Tool 자동 판단) |

## 환경 변수 (.env)

```env
DISCORD_TOKEN=          # Discord 봇 토큰
SUB_SERVER_URL=         # 서브 서버 주소
SUB_MAC_ADDRESS=        # WOL MAC 주소
LLM_SERVER_URL=         # LLM 서버 주소
REMINDER_CHANNEL_ID=    # 알림 채널 ID
```

## 개발 단계

- [x] Phase 1: 서브 FastAPI 서버
- [x] Phase 2: Discord Bot + LLM + Tool Router
- [ ] Phase 3: 리마인드 자동화 (구현 완료, 테스트 필요)
- [ ] Phase 4: 카카오톡 파일 전송
- [ ] Phase 5: Memory + 대형 모델 업그레이드
