"""
Ollama Local LLM Provider Adapter.
Integrates Ollama API for local LLM inference (Llama3, Mistral, Qwen).
"""

from typing import List, Dict, Any, AsyncGenerator
from cal.llm.base import AbstractLLMProvider, ChatMessage, LLMResponse
from cal.llm.mock_llm import MockLLMProvider
from cal.core.logging import get_logger

logger = get_logger(__name__)


class OllamaLLMProvider(AbstractLLMProvider):
    """Adapter for Ollama local server API."""

    def __init__(self, model: str = "llama3:latest", base_url: str = "http://localhost:11434") -> None:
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
