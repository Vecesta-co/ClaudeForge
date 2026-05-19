# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================


from anthropic import AsyncAnthropic

from clauseforge.core.config import Settings
from clauseforge.llm.adapter import LLMAdapter


class AnthropicAdapter(LLMAdapter):
    def __init__(self, config: Settings) -> None:
        if not config.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is not set")
        self.client = AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)
        self.model = "claude-3-opus-20240229"
        self.max_tokens = config.MAX_TOKENS

    async def complete(self, prompt: str, system: str = "", max_tokens: int | None = None) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens or self.max_tokens,
            system=system,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        return response.content[0].text if response.content else ""

    def is_available(self) -> bool:
        return True
