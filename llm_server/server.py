"""
JAVIS LLM 추론 서버
Gemma 2 8B 모델을 로드하고 추론 엔드포인트를 제공한다.

참고: Ollama를 사용할 경우 이 서버 대신 Ollama를 직접 사용할 수 있습니다.
      이 서버는 직접 HuggingFace 모델을 로드하여 사용하는 대안입니다.
"""
import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

# ── 설정 ───────────────────────────────────────────────────
MODEL_NAME = os.getenv("LLM_MODEL_NAME", "google/gemma-2-2b-it")
DEVICE = os.getenv("LLM_DEVICE", "auto")
SERVER_PORT = int(os.getenv("LLM_PORT", "11434"))

# ── 모델 로드 ─────────────────────────────────────────────
model = None
tokenizer = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """서버 시작 시 모델을 로드한다."""
    global model, tokenizer

    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        import torch

        print(f"🧠 모델 로딩 중: {MODEL_NAME}")
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            device_map=DEVICE,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        )
        print(f"✅ 모델 로드 완료: {MODEL_NAME}")
        if torch.cuda.is_available():
            print(f"🎮 GPU: {torch.cuda.get_device_name(0)}")
            print(f"📊 VRAM: {torch.cuda.memory_allocated(0) / 1024**3:.1f}GB 사용 중")
    except Exception as e:
        print(f"⚠️ 모델 로드 실패: {e}")
        print("   Ollama를 사용하거나 모델 경로를 확인하세요.")

    yield

    print("🛑 LLM 서버 종료")


app = FastAPI(
    title="JAVIS LLM Server",
    description="Distributed AI Assistant - Reasoning Layer",
    version="0.1.0",
    lifespan=lifespan,
)


# ── 모델 ───────────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str  # "system" | "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    model: str = MODEL_NAME
    messages: list[ChatMessage]
    stream: bool = False
    options: Optional[dict] = None


class ChatResponse(BaseModel):
    model: str
    message: ChatMessage
    done: bool = True


# ── Ollama 호환 엔드포인트 ─────────────────────────────────
@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Ollama 호환 /api/chat 엔드포인트"""
    if model is None or tokenizer is None:
        return ChatResponse(
            model=req.model,
            message=ChatMessage(
                role="assistant",
                content="⚠️ 모델이 로드되지 않았습니다.",
            ),
        )

    # 대화 기록을 프롬프트로 변환
    prompt_parts = []
    for msg in req.messages:
        if msg.role == "system":
            prompt_parts.append(f"<start_of_turn>system\n{msg.content}<end_of_turn>")
        elif msg.role == "user":
            prompt_parts.append(f"<start_of_turn>user\n{msg.content}<end_of_turn>")
        elif msg.role == "assistant":
            prompt_parts.append(f"<start_of_turn>model\n{msg.content}<end_of_turn>")

    prompt_parts.append("<start_of_turn>model\n")
    prompt = "\n".join(prompt_parts)

    # 추론 옵션
    options = req.options or {}
    temperature = options.get("temperature", 0.7)
    top_p = options.get("top_p", 0.9)
    max_new_tokens = options.get("max_new_tokens", 2048)

    try:
        import torch

        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
            )

        response_text = tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True,
        )

        return ChatResponse(
            model=req.model,
            message=ChatMessage(role="assistant", content=response_text.strip()),
        )

    except Exception as e:
        return ChatResponse(
            model=req.model,
            message=ChatMessage(role="assistant", content=f"⚠️ 추론 오류: {str(e)}"),
        )


@app.get("/api/tags")
async def list_models():
    """사용 가능한 모델 목록 (Ollama 호환)."""
    return {
        "models": [
            {
                "name": MODEL_NAME,
                "modified_at": "2026-01-01T00:00:00Z",
                "size": 0,
            }
        ]
    }


@app.get("/status")
async def status():
    """서버 상태 확인."""
    import torch
    return {
        "status": "online",
        "model": MODEL_NAME,
        "model_loaded": model is not None,
        "cuda_available": torch.cuda.is_available(),
        "device": str(model.device) if model else "N/A",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=SERVER_PORT,
        reload=False,  # 모델 재로드 방지
    )
