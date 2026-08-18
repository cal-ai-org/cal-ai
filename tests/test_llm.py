"""
Unit tests for LLM Router and Tool Calling.
"""

import pytest
import asyncio
from cal.core.bus import EventBus
from cal.llm.tool_calling import ToolRegistry
from cal.llm.router import LLMRouter
from cal.llm.base import ChatMessage


def test_llm_tool_execution():
    async def _run():
        bus = EventBus()
        tools = ToolRegistry()
        
        # Register dummy tool
        tools.register_tool(
            name="get_weather",
            description="Gets weather",
            parameters_schema={"type": "object", "properties": {"location": {"type": "string"}}},
            handler=lambda args: {"temp": "72F", "loc": args.get("location")}
        )

        router = LLMRouter(bus, tools)
        response = await router.generate_response(
            messages=[ChatMessage(role="user", content="What is the weather in Paris?")],
            context={"user_name": "Tester", "location": "Paris"}
        )
        assert response != ""

    asyncio.run(_run())
