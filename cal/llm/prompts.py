"""
Prompt Templates and Dynamic System Context Formatter.
Constructs persona guidelines, user context, memory injections, and plugin tool instructions.
"""

from typing import Dict, Any, List
from cal.llm.base import ChatMessage


DEFAULT_SYSTEM_PROMPT = """You are Cal, an enterprise-quality, intelligent, modular voice assistant.
Your responses are concise, clear, natural, and directly helpful for spoken output.
Avoid verbose markdown formatting when responding unless explicitly requested.

Context Information:
- Current User: {user_name}
- Current Location: {location}
- Current Date/Time: {current_time}

Available Plugins & Tools:
{tools_summary}
"""


class SystemPromptBuilder:
    """Constructs dynamic system prompts based on runtime state and available tools."""

    @staticmethod
    def build_system_message(
        context: Dict[str, Any],
        tools: List[Dict[str, Any]] | None = None
    ) -> ChatMessage:
        import time
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        user_name = context.get("user_name", "User")
        location = context.get("location", "Unknown")

        tools_summary_lines = []
        if tools:
            for t in tools:
                fn = t.get("function", {})
                name = fn.get("name", "unknown")
                desc = fn.get("description", "")
                tools_summary_lines.append(f"- {name}: {desc}")
        tools_summary = "\n".join(tools_summary_lines) if tools_summary_lines else "None"

        content = DEFAULT_SYSTEM_PROMPT.format(
            user_name=user_name,
            location=location,
            current_time=current_time,
            tools_summary=tools_summary
        )

        return ChatMessage(role="system", content=content)
