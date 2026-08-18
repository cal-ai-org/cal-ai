"""
LLM Router and Orchestrator.
Manages provider routing, prompt formatting, tool call validation & execution cycles, retries, and events.
"""

from typing import Dict, List, Any, AsyncGenerator
import json
from cal.llm.base import AbstractLLMProvider, ChatMessage, LLMResponse, ToolCall
from cal.llm.mock_llm import MockLLMProvider
from cal.llm.openai_llm import OpenAILLMProvider
from cal.llm.anthropic_llm import AnthropicLLMProvider
from cal.llm.gemini_llm import GeminiLLMProvider
from cal.llm.ollama import OllamaLLMProvider
from cal.llm.llama_cpp import LlamaCppLLMProvider
from cal.llm.prompts import SystemPromptBuilder
from cal.llm.tool_calling import ToolRegistry
from cal.core.bus import EventBus, Event
from cal.core.logging import get_logger

logger = get_logger(__name__)


class LLMRouter:
    """Central orchestrator for LLM generation, tool call execution, and model routing."""

    def __init__(self, event_bus: EventBus, tool_registry: ToolRegistry) -> None:
        self.event_bus = event_bus
        self.tool_registry = tool_registry
        self._providers: Dict[str, AbstractLLMProvider] = {
            "mock": MockLLMProvider(),
            "openai": OpenAILLMProvider(),
            "anthropic": AnthropicLLMProvider(),
            "gemini": GeminiLLMProvider(),
            "ollama": OllamaLLMProvider(),
            "llama_cpp": LlamaCppLLMProvider(),
        }
        self._active_provider_name = "mock"

    @property
    def active_provider(self) -> AbstractLLMProvider:
        return self._providers[self._active_provider_name]

    def register_provider(self, name: str, provider: AbstractLLMProvider) -> None:
        self._providers[name] = provider
        logger.info("Registered LLM Provider", provider=name)

    def set_provider(self, name: str) -> None:
        if name not in self._providers:
            raise ValueError(f"LLM Provider '{name}' is not registered.")
        self._active_provider_name = name
        logger.info("Switched active LLM Provider", provider=name)

    async def generate_response(
        self,
        messages: List[ChatMessage],
        context: Dict[str, Any],
        max_tool_rounds: int = 3
    ) -> str:
        """
        Orchestrate LLM prompt construction, generation, tool invocation loop, and final response.
        """
        logger.info("Starting LLM generation pipeline...")
        await self.event_bus.publish(Event(name="llm.started", payload={"messages_count": len(messages)}))

        tools_schema = self.tool_registry.get_tool_schemas()
        system_msg = SystemPromptBuilder.build_system_message(context, tools=tools_schema)
        
        full_messages = [system_msg] + messages

        for _round in range(max_tool_rounds):
            response = await self.active_provider.generate(
                messages=full_messages,
                tools=tools_schema if tools_schema else None
            )

            # Check if LLM generated tool calls
            if response.tool_calls:
                for tc in response.tool_calls:
                    logger.info("LLM requested Tool Call", tool_name=tc.function_name)
                    await self.event_bus.publish(Event(
                        name="tool.called",
                        payload={"tool_name": tc.function_name, "arguments": tc.arguments}
                    ))

                    # Execute tool safely
                    result = await self.tool_registry.execute_tool_call(tc)
                    result_str = json.dumps(result) if not isinstance(result, str) else result

                    # Append tool execution result back to conversation context
                    full_messages.append(ChatMessage(
                        role="assistant",
                        content="",
                        tool_calls=[tc]
                    ))
                    full_messages.append(ChatMessage(
                        role="tool",
                        content=result_str,
                        tool_call_id=tc.id,
                        name=tc.function_name
                    ))
                continue

            # Return text response
            await self.event_bus.publish(Event(name="llm.finished", payload={"content": response.content}))
            return response.content

        # Fallback if max tool rounds reached
        fallback_msg = full_messages[-1].content or "Tool processing complete."
        await self.event_bus.publish(Event(name="llm.finished", payload={"content": fallback_msg}))
        return fallback_msg
