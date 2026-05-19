# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from abc import ABC, abstractmethod

from clauseforge.core.config import LLMProvider, Settings


class LLMAdapter(ABC):
    @abstractmethod
    async def complete(self, prompt: str, system: str = "", max_tokens: int | None = None) -> str:
        """Complete the prompt using the LLM."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the LLM provider is available."""
        pass


def get_adapter(provider: str, config: Settings) -> LLMAdapter:
    from clauseforge.llm.anthropic_provider import AnthropicAdapter
    from clauseforge.llm.ollama_provider import OllamaAdapter
    from clauseforge.llm.openai_provider import OpenAIAdapter

    if provider == LLMProvider.OLLAMA:
        return OllamaAdapter(config)
    elif provider == LLMProvider.OPENAI:
        return OpenAIAdapter(config)
    elif provider == LLMProvider.ANTHROPIC:
        return AnthropicAdapter(config)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
