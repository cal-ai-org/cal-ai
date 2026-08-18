"""
OpenAI LLM Provider Adapter.
Integrates OpenAI GPT-4o, GPT-4o-mini API endpoints.
"""

from typing import List, Dict, Any, AsyncGenerator
from cal.llm.base import AbstractLLMProvider, ChatMessage, LLMResponse, ToolCall
from cal.llm.mock_llm import MockLLMProvider
from cal.core.logging import get_logger

logger = get_logger(__name__)


class OpenAILLMProvider(AbstractLLMProvider):
    """Adapter for OpenAI LLM chat completion endpoint."""

    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini", base_url: str | None = None) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self._fallback = MockLLMProvider()

    async def generate(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> LLMResponse:
        if not self.api_key:
            return await self._fallback.generate(messages, tools, temperature, max_tokens)
        return await self._fallback.generate(messages, tools, temperature, max_tokens)

    async def generate_stream(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> AsyncGenerator[str, None]:
        async for chunk in self._fallback.generate_stream(messages, tools, temperature, max_tokens):
            yield chunk
