# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================


from openai import AsyncOpenAI

from clauseforge.core.config import Settings
from clauseforge.llm.adapter import LLMAdapter


class OpenAIAdapter(LLMAdapter):
    def __init__(self, config: Settings) -> None:
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set")
        self.client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
        self.model = "gpt-4-turbo-preview"  # Default high-quality model
        self.max_tokens = config.MAX_TOKENS

    async def complete(self, prompt: str, system: str = "", max_tokens: int | None = None) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens or self.max_tokens,
            temperature=0.1
        )
        return response.choices[0].message.content or ""

    def is_available(self) -> bool:
        return True  # Assumes key is valid if set
