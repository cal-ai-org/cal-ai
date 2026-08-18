"""
Example: Creating and dynamically registering a custom Cal plugin.
"""

import asyncio
from cal.plugins.sdk import Plugin, PluginManifest
from cal.services.assistant import CalAssistant


class TranslationPlugin(Plugin):
    name = "translator"
    description = "Translates text between languages."
    permissions = ["internet"]

    tool_schema = {
        "type": "object",
        "properties": {
            "text": {"type": "string", "description": "Text to translate"},
            "target_lang": {"type": "string", "description": "Target language ISO code e.g. 'es', 'fr'"}
        },
        "required": ["text", "target_lang"]
    }

    async def execute(self, arguments: dict) -> dict:
        text = arguments.get("text", "")
        target = arguments.get("target_lang", "es")
        return {"original": text, "translated": f"[Translated to {target}]: {text}", "language": target}


async def main():
    assistant = CalAssistant()
    await assistant.start()

    # Create manifest
    manifest = PluginManifest(
        name="translator",
        version="1.0.0",
        description="Translates text between languages.",
        permissions=["internet"]
    )

    # Instantiate and register custom plugin directly
    plugin_instance = TranslationPlugin(manifest=manifest, event_bus=assistant.event_bus)
    assistant.plugin_registry.register(plugin_instance)
    assistant.tool_registry.register_tool(
        name="translator",
        description=manifest.description,
        parameters_schema=TranslationPlugin.tool_schema,
        handler=plugin_instance.execute
    )

    print("Custom Translation Plugin Registered Successfully!")
    res = await assistant.interact("Translate 'Hello World' into Spanish.")
    print("Assistant Result:", res)

    await assistant.stop()


if __name__ == "__main__":
    asyncio.run(main())
