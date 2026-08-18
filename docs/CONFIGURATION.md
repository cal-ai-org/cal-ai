# Cal Configuration Reference

Cal is configured via `config/cal.yaml` and environment variables.

## Configuration Schema

| Subsystem | Parameter | Type | Default | Description |
|---|---|---|---|---|
| `system` | `environment` | string | `development` | System mode (`development`, `production`) |
| `logging` | `level` | string | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `wakeword`| `engine` | string | `dummy` | Wake word engine (`dummy`, `openwakeword`, `picovoice`) |
| `vad` | `engine` | string | `energy` | VAD engine (`energy`, `webrtc`, `silero`) |
| `stt` | `engine` | string | `mock` | STT engine (`mock`, `faster_whisper`, `vosk`, `openai`, `deepgram`) |
| `tts` | `engine` | string | `mock` | TTS engine (`mock`, `edge`, `openai`, `pyttsx`) |
| `llm` | `provider` | string | `mock` | LLM provider (`mock`, `openai`, `anthropic`, `gemini`, `ollama`) |
| `memory` | `semantic_backend`| string | `builtin` | Vector store (`builtin`, `faiss`, `chroma`, `lancedb`) |

## Environment Overrides

Any setting in `cal.yaml` can be overridden by environment variables using `CAL_<SECTION>__<KEY>` format:

```bash
export CAL_LLM__PROVIDER="openai"
export CAL_LLM__API_KEY="sk-..."
export CAL_STT__ENGINE="faster_whisper"
```
