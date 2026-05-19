# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import logging

import httpx

from clauseforge.core.config import Settings
from clauseforge.llm.adapter import LLMAdapter

logger = logging.getLogger(__name__)


class OllamaAdapter(LLMAdapter):
    def __init__(self, config: Settings) -> None:
        self.base_url = config.OLLAMA_BASE_URL
        self.model = config.OLLAMA_MODEL
        self.max_tokens = config.MAX_TOKENS

    async def complete(self, prompt: str, system: str = "", max_tokens: int | None = None) -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system,
            "format": "json",
            "stream": False,
            "options": {
                "num_predict": max_tokens or self.max_tokens
            }
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json().get("response", "")
        except Exception as e:
            msg = f"Ollama connection error: {e}. Is Ollama running at {self.base_url}?"
            logger.error(msg)
            raise ConnectionError(msg) from e

    def is_available(self) -> bool:
        try:
            response = httpx.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = [m["name"] for m in response.json().get("models", [])]
                return any(self.model in m for m in models)
            return False
        except Exception:
            return False
