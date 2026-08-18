# Cal System Architecture

Cal is a production-ready, enterprise-grade, asynchronous voice assistant framework designed with strict modularity, decoupled interfaces, and event-driven architecture.

```
                    ┌─────────────────────────┐
                    │      Cal Assistant      │
                    └────────────┬────────────┘
                                 │
           ┌─────────────────────┼─────────────────────┐
           ▼                     ▼                     ▼
┌────────────────────┐ ┌──────────────────┐ ┌────────────────────┐
│     Event Bus      │ │  DI Container    │ │ Lifecycle Manager  │
└──────────┬─────────┘ └──────────────────┘ └────────────────────┘
           │
 ┌─────────┴───────────────────────────────────────────────────────┐
 │                                                                 │
 ▼                                                                 ▼
┌──────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌──────────┐
│  Audio Pipeline  │  │ Speech Engines  │  │ LLM & Tooling   │  │  Memory  │
│ (Mic/DSP/Spk)    │  │ (STT/TTS/VAD/WW)│  │ (Multi-Provider)│  │ (Vector) │
└──────────────────┘  └─────────────────┘  └─────────────────┘  └──────────┘
```

## Core Principles

1. **Everything is a Module**: No component is hardcoded. STT, TTS, LLM providers, Wake Word engines, and Memory stores implement Abstract Base Classes (ABCs) and can be hot-swapped at runtime.
2. **Event-Driven Communication**: Subsystems communicate exclusively by publishing and subscribing to typed events on the async `EventBus` (`audio.frame`, `wakeword.detected`, `transcript.ready`, `llm.started`, `tts.finished`).
3. **Dependency Injection**: Subsystem dependencies are registered in `Container` and dynamically resolved, supporting singletons and transient instances.
4. **Sandboxed Plugin Architecture**: Features are implemented as isolated plugins declared with explicit manifest files (`manifest.json`), permissions, configuration defaults, and dynamic hot-loading capabilities.

## Event System Hierarchy

- `audio.frame`: Raw PCM audio frames from microphone stream.
- `wakeword.detected`: Emitted when wake word engine identifies activation keyword.
- `vad.speech_started` / `vad.speech_ended`: Speech onset and silence duration events.
- `transcript.ready`: Speech-to-text engine completes transcription.
- `llm.started` / `llm.finished`: LLM inference start and completion.
- `tool.called`: LLM requests tool execution via registered plugin handler.
- `tts.started` / `tts.finished`: Speech synthesis rendering start and finish.
- `audio.interrupted`: Speech interruption / barge-in event flushing speaker output.
