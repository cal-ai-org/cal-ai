# Cal Plugin SDK & Developer Guide

Plugins extend Cal with new capabilities and tools accessible by LLM reasoning engines.

## Plugin Anatomy

Every plugin resides in its own directory under `plugins/`:

```
plugins/my_plugin/
├── manifest.json
├── plugin.py
└── config.yaml
```

### 1. `manifest.json`

```json
{
  "name": "my_plugin",
  "version": "1.0.0",
  "description": "Short summary of what this plugin does.",
  "author": "Your Name",
  "entrypoint": "plugin.py",
  "permissions": ["internet"],
  "config_defaults": {
    "api_url": "https://api.example.com"
  }
}
```

### 2. `plugin.py`

```python
from typing import Dict, Any
from cal.plugins.sdk import Plugin

class MyCustomPlugin(Plugin):
    name = "MyPlugin"
    description = "Fetches custom data."
    permissions = ["internet"]

    tool_schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Query string"}
        },
        "required": ["query"]
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        query = arguments.get("query", "")
        return {"status": "success", "result": f"Processed: {query}"}
```
