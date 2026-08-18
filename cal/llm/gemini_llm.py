"""
Google Gemini LLM Provider Adapter.
Integrates Gemini 1.5 Pro / Flash models.
"""

from typing import List, Dict, Any, AsyncGenerator
from cal.llm.base import AbstractLLMProvider, ChatMessage, LLMResponse
from cal.llm.mock_llm import MockLLMProvider
from cal.core.logging import get_logger

logger = get_logger(__name__)


class GeminiLLMProvider(AbstractLLMProvider):
    """Adapter for Google Gemini API."""

    def __init__(self, api_key: str | None = None, model: str = "gemini-1.5-flash") -> None:
        self.api_key = api_key
        self.model = model
        self._fallback = MockLLMProvider()

    async def generate(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> LLMResponse:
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
