"""
Embedded Web Dashboard Interface for Cal.
Serves a modern glassmorphic dashboard web application.
"""

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cal AI - Voice Assistant Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #090d16;
            --card-bg: rgba(22, 31, 48, 0.7);
            --border: rgba(255, 255, 255, 0.08);
            --accent: #6366f1;
            --accent-glow: rgba(99, 102, 241, 0.35);
            --text: #f3f4f6;
            --text-dim: #9ca3af;
            --success: #10b981;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Inter', sans-serif; }
        body { background: var(--bg); color: var(--text); padding: 24px; min-height: 100vh; }

        .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; }
        .logo { font-size: 24px; font-weight: 700; background: linear-gradient(135deg, #a5b4fc, #6366f1); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .badge { background: rgba(16, 185, 129, 0.15); color: var(--success); padding: 6px 14px; border-radius: 20px; font-size: 13px; font-weight: 600; border: 1px solid rgba(16, 185, 129, 0.3); }

        .grid { display: grid; grid-template-columns: 2fr 1fr; gap: 24px; }
        .card { background: var(--card-bg); backdrop-filter: blur(12px); border: 1px solid var(--border); border-radius: 16px; padding: 20px; }
        .card-title { font-size: 16px; font-weight: 600; margin-bottom: 16px; color: #e0e7ff; }

        .chat-box { height: 350px; overflow-y: auto; border: 1px solid var(--border); border-radius: 12px; padding: 14px; background: rgba(10, 15, 26, 0.5); display: flex; flex-direction: column; gap: 10px; }
        .msg { max-width: 80%; padding: 10px 14px; border-radius: 10px; font-size: 14px; line-height: 1.4; }
        .msg.user { align-self: flex-end; background: var(--accent); color: white; }
        .msg.assistant { align-self: flex-start; background: rgba(255, 255, 255, 0.06); color: var(--text); border: 1px solid var(--border); }

        .input-row { display: flex; gap: 10px; margin-top: 14px; }
        input[type="text"] { flex: 1; background: rgba(15, 23, 42, 0.8); border: 1px solid var(--border); border-radius: 8px; padding: 12px; color: white; outline: none; }
        button { background: var(--accent); color: white; border: none; padding: 12px 20px; border-radius: 8px; font-weight: 600; cursor: pointer; transition: 0.2s; }
        button:hover { box-shadow: 0 0 15px var(--accent-glow); }

        .metric-item { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid var(--border); font-size: 14px; }
        .plugin-item { padding: 10px; background: rgba(255,255,255,0.03); border-radius: 8px; margin-bottom: 8px; font-size: 13px; }
        .plugin-name { font-weight: 600; color: #a5b4fc; }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">CAL.AI Voice Assistant</div>
        <div class="badge" id="status-badge">System Running</div>
    </div>

    <div class="grid">
        <div class="card">
            <div class="card-title">Live Assistant Interaction</div>
            <div class="chat-box" id="chat-box">
                <div class="msg assistant">Hello! I am Cal, your modular Python voice assistant. How can I help you today?</div>
            </div>
            <div class="input-row">
                <input type="text" id="user-input" placeholder="Type a message or command (e.g. 'What is the weather in New York?')..." onkeydown="if(event.key==='Enter') sendMessage()">
                <button onclick="sendMessage()">Send</button>
            </div>
        </div>

        <div style="display: flex; flex-direction: column; gap: 24px;">
            <div class="card">
                <div class="card-title">Telemetry & Metrics</div>
                <div class="metric-item"><span>STT Average Latency</span><span id="m-stt" style="color: #a5b4fc;">0 ms</span></div>
                <div class="metric-item"><span>LLM Average Latency</span><span id="m-llm" style="color: #a5b4fc;">0 ms</span></div>
                <div class="metric-item"><span>TTS Average Latency</span><span id="m-tts" style="color: #a5b4fc;">0 ms</span></div>
                <div class="metric-item"><span>Memory Usage</span><span id="m-mem">0 MB</span></div>
                <div class="metric-item"><span>Uptime</span><span id="m-uptime">0 s</span></div>
            </div>

            <div class="card">
                <div class="card-title">Active Plugins</div>
                <div id="plugin-list">Loading plugins...</div>
            </div>
        </div>
    </div>

    <script>
        async function sendMessage() {
            const input = document.getElementById("user-input");
            const text = input.value.trim();
            if (!text) return;

            const chatBox = document.getElementById("chat-box");
            chatBox.innerHTML += `<div class="msg user">${text}</div>`;
            input.value = "";
            chatBox.scrollTop = chatBox.scrollHeight;

            try {
                const res = await fetch("/api/v1/interact", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({text: text})
                });
                const data = await res.json();
                chatBox.innerHTML += `<div class="msg assistant">${data.response || data.message}</div>`;
                chatBox.scrollTop = chatBox.scrollHeight;
            } catch (err) {
                chatBox.innerHTML += `<div class="msg assistant" style="color: #ef4444;">Error connecting to Cal API.</div>`;
            }
        }

        async function fetchMetrics() {
            try {
                const res = await fetch("/api/v1/metrics");
                const data = await res.json();
                if (data.metrics) {
                    const m = data.metrics;
                    document.getElementById("m-stt").innerText = (m.average_latencies_ms.stt || 0) + " ms";
                    document.getElementById("m-llm").innerText = (m.average_latencies_ms.llm || 0) + " ms";
                    document.getElementById("m-tts").innerText = (m.average_latencies_ms.tts || 0) + " ms";
                    document.getElementById("m-mem").innerText = (m.memory_usage_mb || 0) + " MB";
                    document.getElementById("m-uptime").innerText = (m.uptime_seconds || 0) + " s";
                }
            } catch(e) {}
        }

        async function fetchPlugins() {
            try {
                const res = await fetch("/api/v1/plugins");
                const data = await res.json();
                if (data.plugins) {
                    const list = document.getElementById("plugin-list");
                    list.innerHTML = data.plugins.map(p => `
                        <div class="plugin-item">
                            <div class="plugin-name">${p.name} <span style="color: var(--text-dim); font-size: 11px;">v${p.version}</span></div>
                            <div style="color: var(--text-dim); font-size: 12px; margin-top: 4px;">${p.description}</div>
                        </div>
                    `).join("");
                }
            } catch(e) {}
        }

        setInterval(fetchMetrics, 2000);
        fetchPlugins();
    </script>
</body>
</html>
"""


def get_dashboard_html() -> str:
    return DASHBOARD_HTML
