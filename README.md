# Cal — Production-Grade Modular Python Voice Assistant Framework

[![Python Version](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Architecture](https://img.shields.io/badge/architecture-Modular%20%2F%20Event--Driven-purple.svg)](#core-architecture)

**Cal** is an enterprise-quality, open-source, event-driven voice assistant framework built with Python 3.12+. Built on solid architecture principles (SOLID, Dependency Injection, Event-Driven Pub/Sub, Sandboxed Plugins), every subsystem in Cal is completely modular and replaceable without modifying core logic.

---

## 🌟 Key Features

* **Event-Driven Pub/Sub Bus**: Asynchronous, strongly-typed event bus powering all inter-module communication (`audio.frame`, `wakeword.detected`, `transcript.ready`, `llm.started`, `tts.finished`).
* **Dependency Injection Container**: Type-safe IoC container mapping abstract interfaces to implementation singletons or transient factories.
* **Pluggable Speech Engines**:
  * **Wake Word**: OpenWakeWord, Picovoice Porcupine, Dummy/Pattern detector.
  * **VAD**: WebRTC VAD, Silero VAD, Adaptive Energy/RMS VAD.
  * **Speech-To-Text (STT)**: Faster-Whisper, Whisper.cpp, Vosk, OpenAI Whisper Cloud, Deepgram.
  * **Text-To-Speech (TTS)**: Edge-TTS, OpenAI TTS, Pyttsx3 System TTS, Local PCM Synthesizer.
* **LLM Orchestration & Tool Calling**: Multi-provider support (OpenAI, Anthropic Claude, Google Gemini, Ollama, llama.cpp, Mock Local Reasoning) with schema-validated tool calling, retries, and prompt templating.
* **Multi-Tier Memory Engine**:
  * **Short-Term Memory**: Rolling conversation context window.
  * **Long-Term Memory**: SQLite persistence engine for transcripts & user facts.
  * **Semantic Memory**: Vector DB abstraction (FAISS, ChromaDB, LanceDB, and Built-in Cosine Store).
* **Sandboxed Plugin SDK**: Dynamic hot-loading and hot-unloading of plugins declared with `manifest.json`, permissions, and configuration defaults.
* **Device Framework**: Abstract device layer with Microphone, Speaker, Bluetooth, Camera, Smart Light, and Smart Switch implementations.
* **Networking & Embedded Web Dashboard**: Built-in async REST API & Web UI Dashboard for real-time status monitoring, chat interaction, and latency telemetry tracking.
* **Cross-Platform**: Fully compatible with Windows, Linux, and macOS.

---

## 🏗️ Architecture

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

---

## 📦 Installation

Install Cal locally in editable mode:

```bash
pip install -e .
```

Or install with optional full speech dependencies:

```bash
pip install -e ".[full]"
```

---

## 🚀 Quick Start

### 1. Run Interactive CLI Mode

Launch the interactive Cal voice assistant CLI shell:

```bash
cal
```

Or directly execute top-level script:

```bash
python main.py
```

### 2. Run Single Query

```bash
cal --query "What is the weather in New York?"
```

### 3. Run Web Server & Dashboard Mode

```bash
cal --mode daemon
```

Open your browser at **[http://127.0.0.1:8080](http://127.0.0.1:8080)** to access the Web Dashboard.

---

## 🧩 Initial Built-In Plugins

Cal ships with 8 initial plugins located under `plugins/`:

1. **Weather**: Get weather reports and forecasts.
2. **Time**: Retrieve current time across timezones.
3. **Calculator**: Evaluate mathematical expressions safely.
4. **Notes**: Record and list user notes.
5. **Clipboard**: Read and update system clipboard text.
6. **File Search**: Search local files by query pattern.
7. **Wikipedia**: Lookup Wikipedia article summaries.
8. **Music Player**: Control playback state (play, pause, next, stop).

---

## 🧪 Testing

Run unit tests using `pytest`:

```bash
pytest
```

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
