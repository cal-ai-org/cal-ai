"""
Example Custom LLM Provider Plugin.
Demonstrates implementing the LLMPlugin interface for integrating fine-tuned or specialized models.
"""

from typing import List, Dict, Any
from cal.plugins.sdk import LLMPlugin
from cal.llm.base import ChatMessage, LLMResponse


class ExampleSpecialistLLMPlugin(LLMPlugin):
    name = "ExampleSpecialistLLM"
    description = "Specialized domain reasoning model."

    async def generate(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> LLMResponse:
        persona = self.config.get("system_persona", "Assistant")
        last_msg = messages[-1].content if messages else ""
        return LLMResponse(
            content=f"[{persona}] Processed prompt: '{last_msg}'. Expert response generated."
        )
