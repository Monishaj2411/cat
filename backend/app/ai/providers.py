import logging
from typing import Protocol

import httpx
from pydantic import BaseModel, Field

from ..config import settings

log = logging.getLogger("cat.ai")


class AIRequest(BaseModel):
    system: str
    prompt: str = Field(max_length=20000)


class AIResponse(BaseModel):
    text: str
    model: str
    tokens: int | None = None  # usage tracking


class AIError(Exception):
    pass


class Provider(Protocol):
    def generate(self, request: AIRequest) -> AIResponse: ...


class OllamaProvider:
    """Free, locally hosted models."""
    def generate(self, request: AIRequest) -> AIResponse:
        base = settings.llm_base_url or "http://localhost:11434"
        try:
            res = httpx.post(f"{base.rstrip('/')}/api/generate", timeout=120, json={
                "model": settings.llm_model, "system": request.system,
                "prompt": request.prompt, "stream": False})
            res.raise_for_status()
            data = res.json()
            reply = AIResponse(text=data["response"], model=settings.llm_model,
                               tokens=data.get("eval_count"))
        except (httpx.HTTPError, KeyError, ValueError) as error:
            raise AIError("The AI provider did not return a usable reply.") from error
        log.info("ai model=%s tokens=%s", reply.model, reply.tokens)
        return reply


PROVIDERS: dict[str, type[Provider]] = {"ollama": OllamaProvider}


def get_provider() -> Provider:
    if settings.llm_provider not in PROVIDERS or not settings.llm_model:
        raise AIError("AI is not configured.")
    return PROVIDERS[settings.llm_provider]()
