"""
Mock / Fallback Rule-Based LLM Provider.
Provides instant offline reasoning and tool invocation matching without requiring API keys.
"""

import asyncio
from typing import List, Dict, Any, AsyncGenerator
from cal.llm.base import AbstractLLMProvider, ChatMessage, LLMResponse, ToolCall
from cal.core.logging import get_logger

logger = get_logger(__name__)


class MockLLMProvider(AbstractLLMProvider):
    """Local offline reasoning provider mapping user queries to text responses or tool calls."""

    async def generate(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> LLMResponse:
        last_msg = messages[-1] if messages else ChatMessage(role="user", content="")

        # If previous message was a tool execution result, return formatted response
        if last_msg.role == "tool":
            return LLMResponse(content=f"Here is the result from {last_msg.name}: {last_msg.content}")

        query_text = last_msg.content.lower()

        # Check for registered tool matches
        registered_tool_names = [t.get("function", {}).get("name") for t in (tools or [])]

        if "weather" in query_text and "weather" in registered_tool_names:
            return LLMResponse(
                content="",
                tool_calls=[
                    ToolCall(
                        id="call_weather_1",
                        function_name="weather",
                        arguments={"location": "New York"}
                    )
                ]
            )

        if "time" in query_text and "time" in registered_tool_names:
            return LLMResponse(
                content="",
                tool_calls=[
                    ToolCall(
                        id="call_time_1",
                        function_name="time",
                        arguments={}
                    )
                ]
            )

        if ("calculate" in query_text or "math" in query_text) and "calculator" in registered_tool_names:
            return LLMResponse(
                content="",
                tool_calls=[
                    ToolCall(
                        id="call_calc_1",
                        function_name="calculator",
                        arguments={"expression": "12 + 30"}
                    )
                ]
            )

        response_text = f"I received your request: '{last_msg.content}'. How else can I assist you?"
        return LLMResponse(content=response_text)

    async def generate_stream(
        self,
        messages: List[ChatMessage],
        tools: List[Dict[str, Any]] | None = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> AsyncGenerator[str, None]:
        res = await self.generate(messages, tools, temperature, max_tokens)
        words = res.content.split()
        for word in words:
            yield word + " "
            await asyncio.sleep(0.02)
