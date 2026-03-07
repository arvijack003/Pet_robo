"""
Control Panel — FastAPI-based Settings & Chat Web UI.

Runs uvicorn on a background thread, opens in browser.
Avoids Tkinter/pygame SDL conflicts on macOS.

Two pages:
  - Settings: Modify pet config live (personality, face, thresholds)
  - Chat: Type messages manually (pauses audio/gesture input)

Communicates with main_pet.py via shared globals and event_queue.
"""

import os
import threading
import webbrowser
import time
import yaml
import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional


# --- Config path ---
_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "pet_config.yaml"
)


def _load_config():
    with open(_CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


def _save_config(cfg):
    with open(_CONFIG_PATH, "w") as f:
        yaml.dump(cfg, f, default_flow_style=False, sort_keys=False,
                  allow_unicode=True)


# --- Pydantic models ---
class ConfigUpdate(BaseModel):
    tone: Optional[str] = None
    face_style: Optional[str] = None
    cooldown_ms: Optional[int] = None
    idle_threshold: Optional[int] = None
    rag_enabled: Optional[bool] = None
    sfx_enabled: Optional[bool] = None


class ChatMessage(BaseModel):
    text: str


class ControlPanel:
    """FastAPI-based control panel with Settings and Chat."""

    def __init__(self, event_queue, put_event_fn, input_mode_ref,
                 pet_ref=None, config_reload_fn=None, port=5123):
        self.event_queue = event_queue
        self.put_event = put_event_fn
        self.input_mode = input_mode_ref
        self.pet = pet_ref
        self.config_reload = config_reload_fn
        self.port = port

        # Pending response (set by main loop, polled by browser)
        self._pending_response = None
        self._response_lock = threading.Lock()

        self.app = FastAPI(title="EMO Control Panel", docs_url=None)
        self._register_routes()

    def _register_routes(self):
        """Register all FastAPI routes."""

        @self.app.get("/", response_class=HTMLResponse)
        async def index():
            return _HTML_PAGE

        @self.app.get("/api/config")
        async def get_config():
            cfg = _load_config()
            personality = cfg.get("personality", {})
            tones = list(personality.get("tones", {}).keys())
            return {
                "tone": personality.get("tone", "frank"),
                "tones": tones,
                "face_style": cfg.get("display", {}).get("face_style", "robo"),
                "cooldown_ms": cfg.get("input", {}).get("cooldown_ms", 2500),
                "idle_threshold": cfg.get("idle", {}).get("threshold_sec", 30),
                "rag_enabled": cfg.get("rag", {}).get("enabled", True),
                "sfx_enabled": cfg.get("sound_effects", {}).get("enabled", True),
                "input_mode": self.input_mode.get("mode", "NORMAL"),
            }

        @self.app.post("/api/config")
        async def set_config(data: ConfigUpdate):
            cfg = _load_config()

            if data.tone is not None:
                cfg["personality"]["tone"] = data.tone
            if data.face_style is not None:
                cfg["display"]["face_style"] = data.face_style
            if data.cooldown_ms is not None:
                cfg["input"]["cooldown_ms"] = data.cooldown_ms
            if data.idle_threshold is not None:
                cfg["idle"]["threshold_sec"] = data.idle_threshold
            if data.rag_enabled is not None:
                cfg["rag"]["enabled"] = data.rag_enabled
            if data.sfx_enabled is not None:
                cfg.setdefault("sound_effects", {})["enabled"] = data.sfx_enabled

            _save_config(cfg)

            if self.config_reload:
                self.config_reload()

            print(f"[PANEL] ✅ Settings saved")
            return {"status": "ok"}

        @self.app.post("/api/chat")
        async def send_chat(msg: ChatMessage):
            text = msg.text.strip()
            if not text:
                return JSONResponse({"error": "empty"}, status_code=400)

            # Set text mode
            self.input_mode["mode"] = "TEXT"
            print(f"[PANEL] Input mode → TEXT")

            # Clear any old response
            with self._response_lock:
                self._pending_response = None

            # Push event
            self.put_event(1, "TEXT_CHAT", {
                "text": text,
                "name": "User",
                "emotion": "NEUTRAL"
            })

            return {"status": "sent"}

        @self.app.get("/api/chat/response")
        async def poll_response():
            with self._response_lock:
                if self._pending_response:
                    resp = self._pending_response
                    self._pending_response = None
                    return {"response": resp, "ready": True}
            return {"ready": False}

        @self.app.get("/api/stats")
        async def get_stats():
            if self.pet:
                return self.pet.get_status()
            return {}

    def show_response(self, text):
        """Called from main loop to deliver Emo's response."""
        with self._response_lock:
            self._pending_response = text
        # Revert input mode
        self.input_mode["mode"] = "NORMAL"
        print("[PANEL] Input mode → NORMAL")

    def run(self):
        """Start uvicorn server (call from thread)."""
        uvicorn.run(
            self.app,
            host="127.0.0.1", port=self.port,
            log_level="error"
        )


def launch_panel(event_queue, put_event_fn, input_mode_ref,
                 pet_ref=None, config_reload_fn=None, port=5123):
    """Launch the control panel on a daemon thread. Returns the instance."""
    panel = ControlPanel(
        event_queue, put_event_fn, input_mode_ref,
        pet_ref, config_reload_fn, port
    )
    thread = threading.Thread(target=panel.run, daemon=True)
    thread.start()

    # Give uvicorn a moment to start, then open browser
    def _open():
        time.sleep(2.0)
        webbrowser.open(f"http://127.0.0.1:{port}")
    threading.Thread(target=_open, daemon=True).start()

    return panel


# =============================================================================
# HTML / CSS / JS — Embedded single-page app
# =============================================================================

_HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>EMO Control Panel</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    font-family: 'Inter', -apple-system, sans-serif;
    background: #0a0a1a;
    color: #e0e0e0;
    min-height: 100vh;
  }

  /* --- NAV TABS --- */
  .nav {
    display: flex;
    background: #12122a;
    border-bottom: 2px solid #1e1e3a;
    position: sticky; top: 0; z-index: 10;
  }
  .nav-btn {
    flex: 1; padding: 16px; text-align: center;
    font-size: 15px; font-weight: 600;
    color: #888; cursor: pointer;
    border: none; background: none;
    transition: all 0.2s;
  }
  .nav-btn:hover { color: #ccc; background: #1a1a35; }
  .nav-btn.active {
    color: #e94560;
    border-bottom: 3px solid #e94560;
    background: #16162e;
  }

  /* --- PAGES --- */
  .page { display: none; padding: 20px; max-width: 600px; margin: 0 auto; }
  .page.active { display: block; }

  /* --- SETTINGS --- */
  .section-title {
    font-size: 14px; font-weight: 700;
    color: #e94560; text-transform: uppercase;
    letter-spacing: 1px; margin: 24px 0 12px;
    padding-bottom: 6px;
    border-bottom: 1px solid #1e1e3a;
  }
  .section-title:first-child { margin-top: 0; }

  .field { margin-bottom: 16px; }
  .field label {
    display: block; font-size: 13px; font-weight: 500;
    color: #aaa; margin-bottom: 6px;
  }

  select, input[type="range"] {
    width: 100%;
    padding: 10px 12px;
    background: #16213e;
    color: #e0e0e0;
    border: 1px solid #2a2a50;
    border-radius: 8px;
    font-size: 14px;
    font-family: inherit;
    outline: none;
    transition: border-color 0.2s;
  }
  select:focus { border-color: #e94560; }
  select option { background: #16213e; }

  input[type="range"] {
    -webkit-appearance: none;
    height: 6px; border-radius: 3px;
    background: #2a2a50; padding: 0;
    border: none; cursor: pointer;
  }
  input[type="range"]::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 18px; height: 18px;
    border-radius: 50%;
    background: #e94560;
    cursor: pointer;
  }

  .range-row {
    display: flex; align-items: center; gap: 12px;
  }
  .range-row input { flex: 1; }
  .range-val {
    min-width: 50px; text-align: right;
    font-weight: 600; color: #e94560;
    font-size: 14px;
  }

  .toggle-row {
    display: flex; align-items: center; gap: 12px;
    padding: 10px 0;
  }
  .toggle {
    position: relative; width: 48px; height: 26px;
    cursor: pointer;
  }
  .toggle input { display: none; }
  .toggle-track {
    position: absolute; inset: 0;
    background: #2a2a50; border-radius: 13px;
    transition: background 0.2s;
  }
  .toggle input:checked + .toggle-track { background: #e94560; }
  .toggle-thumb {
    position: absolute; top: 3px; left: 3px;
    width: 20px; height: 20px;
    background: #e0e0e0; border-radius: 50%;
    transition: transform 0.2s;
  }
  .toggle input:checked ~ .toggle-thumb { transform: translateX(22px); }

  .apply-btn {
    width: 100%; padding: 14px; margin-top: 24px;
    background: linear-gradient(135deg, #e94560, #c81e45);
    color: white; font-size: 15px; font-weight: 700;
    border: none; border-radius: 10px;
    cursor: pointer; transition: transform 0.1s, box-shadow 0.2s;
  }
  .apply-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(233,69,96,0.4);
  }
  .apply-btn:active { transform: translateY(0); }

  .toast {
    position: fixed; bottom: 20px; left: 50%;
    transform: translateX(-50%) translateY(100px);
    background: #1b8c5a; color: white;
    padding: 12px 24px; border-radius: 8px;
    font-weight: 600; font-size: 14px;
    transition: transform 0.3s ease;
    z-index: 100;
  }
  .toast.show { transform: translateX(-50%) translateY(0); }

  /* --- CHAT --- */
  .chat-container {
    display: flex; flex-direction: column;
    height: calc(100vh - 70px);
  }
  .chat-messages {
    flex: 1; overflow-y: auto;
    padding: 12px 0;
    scroll-behavior: smooth;
  }
  .msg {
    margin-bottom: 12px;
    padding: 10px 14px;
    border-radius: 12px;
    max-width: 85%;
    font-size: 14px;
    line-height: 1.5;
    animation: fadeIn 0.2s ease;
  }
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .msg.user {
    background: #16213e;
    margin-left: auto;
    border-bottom-right-radius: 4px;
  }
  .msg.user .sender { color: #4fc3f7; }
  .msg.emo {
    background: #1a1230;
    border: 1px solid #2a1a45;
    border-bottom-left-radius: 4px;
  }
  .msg.emo .sender { color: #e94560; }
  .msg.system {
    text-align: center; color: #555;
    font-size: 12px; font-style: italic;
    max-width: 100%;
  }
  .sender {
    font-weight: 700; font-size: 12px;
    margin-bottom: 4px; display: block;
  }

  .thinking {
    display: inline-flex; gap: 4px; padding: 8px 14px;
  }
  .thinking span {
    width: 8px; height: 8px;
    background: #e94560; border-radius: 50%;
    animation: bounce 1.4s infinite;
  }
  .thinking span:nth-child(2) { animation-delay: 0.2s; }
  .thinking span:nth-child(3) { animation-delay: 0.4s; }
  @keyframes bounce {
    0%, 80%, 100% { transform: translateY(0); }
    40% { transform: translateY(-8px); }
  }

  .chat-input-row {
    display: flex; gap: 8px;
    padding: 12px 0;
    border-top: 1px solid #1e1e3a;
  }
  .chat-input {
    flex: 1; padding: 12px 16px;
    background: #16213e; color: #e0e0e0;
    border: 1px solid #2a2a50; border-radius: 10px;
    font-size: 14px; font-family: inherit;
    outline: none; transition: border-color 0.2s;
  }
  .chat-input:focus { border-color: #e94560; }
  .chat-input::placeholder { color: #555; }
  .send-btn {
    padding: 12px 20px;
    background: linear-gradient(135deg, #e94560, #c81e45);
    color: white; font-weight: 700; font-size: 14px;
    border: none; border-radius: 10px;
    cursor: pointer; transition: transform 0.1s;
  }
  .send-btn:hover { transform: scale(1.02); }
  .send-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
</head>
<body>

<!-- NAV -->
<div class="nav">
  <button class="nav-btn active" onclick="showPage('settings', this)">⚙ Settings</button>
  <button class="nav-btn" onclick="showPage('chat', this)">💬 Chat</button>
</div>

<!-- SETTINGS PAGE -->
<div id="settings" class="page active">
  <div class="section-title">🎭 Personality</div>
  <div class="field">
    <label>Tone</label>
    <select id="tone"></select>
  </div>

  <div class="section-title">🖥 Display</div>
  <div class="field">
    <label>Face Style</label>
    <select id="face_style">
      <option value="cat">Cat</option>
      <option value="robo">Robo</option>
      <option value="anime">Anime</option>
      <option value="cyber">Cyber</option>
      <option value="mech">Mech</option>
    </select>
  </div>

  <div class="section-title">🎤 Input</div>
  <div class="field">
    <label>Input Cooldown</label>
    <div class="range-row">
      <input type="range" id="cooldown" min="500" max="5000" step="100">
      <span class="range-val" id="cooldown_val">2500ms</span>
    </div>
  </div>
  <div class="field">
    <label>Idle Threshold</label>
    <div class="range-row">
      <input type="range" id="idle" min="5" max="120" step="5">
      <span class="range-val" id="idle_val">30s</span>
    </div>
  </div>

  <div class="section-title">📚 RAG</div>
  <div class="toggle-row">
    <label class="toggle">
      <input type="checkbox" id="rag_enabled">
      <div class="toggle-track"></div>
      <div class="toggle-thumb"></div>
    </label>
    <span>RAG Enabled</span>
  </div>

  <div class="section-title">🔊 Sound Effects</div>
  <div class="toggle-row">
    <label class="toggle">
      <input type="checkbox" id="sfx_enabled">
      <div class="toggle-track"></div>
      <div class="toggle-thumb"></div>
    </label>
    <span>Pet Sounds (purrs, meows, etc.)</span>
  </div>

  <button class="apply-btn" onclick="applySettings()">✅ Apply Settings</button>
</div>

<!-- CHAT PAGE -->
<div id="chat" class="page">
  <div class="chat-container">
    <div class="chat-messages" id="chatMessages">
      <div class="msg system">Type a message to chat with Emo.<br>Audio &amp; gesture inputs pause while you type.</div>
    </div>
    <div class="chat-input-row">
      <input type="text" class="chat-input" id="chatInput"
             placeholder="Say something to Emo..." autocomplete="off">
      <button class="send-btn" id="sendBtn" onclick="sendMessage()">Send</button>
    </div>
  </div>
</div>

<!-- TOAST -->
<div class="toast" id="toast">Settings saved!</div>

<script>
// --- PAGE SWITCHING ---
function showPage(page, btn) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById(page).classList.add('active');
  btn.classList.add('active');
}

// --- LOAD CONFIG ---
async function loadConfig() {
  const r = await fetch('/api/config');
  const cfg = await r.json();

  const toneSelect = document.getElementById('tone');
  toneSelect.innerHTML = '';
  cfg.tones.forEach(t => {
    const opt = document.createElement('option');
    opt.value = t;
    opt.textContent = t.charAt(0).toUpperCase() + t.slice(1).replace('_', ' ');
    if (t === cfg.tone) opt.selected = true;
    toneSelect.appendChild(opt);
  });

  document.getElementById('face_style').value = cfg.face_style;
  document.getElementById('cooldown').value = cfg.cooldown_ms;
  document.getElementById('cooldown_val').textContent = cfg.cooldown_ms + 'ms';
  document.getElementById('idle').value = cfg.idle_threshold;
  document.getElementById('idle_val').textContent = cfg.idle_threshold + 's';
  document.getElementById('rag_enabled').checked = cfg.rag_enabled;
  document.getElementById('sfx_enabled').checked = cfg.sfx_enabled;
}

// --- SLIDERS ---
document.getElementById('cooldown').addEventListener('input', e => {
  document.getElementById('cooldown_val').textContent = e.target.value + 'ms';
});
document.getElementById('idle').addEventListener('input', e => {
  document.getElementById('idle_val').textContent = e.target.value + 's';
});

// --- APPLY ---
async function applySettings() {
  const data = {
    tone: document.getElementById('tone').value,
    face_style: document.getElementById('face_style').value,
    cooldown_ms: parseInt(document.getElementById('cooldown').value),
    idle_threshold: parseInt(document.getElementById('idle').value),
    rag_enabled: document.getElementById('rag_enabled').checked,
    sfx_enabled: document.getElementById('sfx_enabled').checked,
  };
  await fetch('/api/config', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
  });
  showToast('Settings saved!');
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2000);
}

// --- CHAT ---
async function sendMessage() {
  const input = document.getElementById('chatInput');
  const text = input.value.trim();
  if (!text) return;

  addMessage('user', text);
  input.value = '';
  document.getElementById('sendBtn').disabled = true;

  await fetch('/api/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text})
  });

  // Show thinking indicator
  const thinkId = 'thinking-' + Date.now();
  const msgs = document.getElementById('chatMessages');
  const div = document.createElement('div');
  div.className = 'msg emo';
  div.id = thinkId;
  div.innerHTML = '<div class="thinking"><span></span><span></span><span></span></div>';
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;

  pollResponse(thinkId);
}

async function pollResponse(thinkId) {
  const startTime = Date.now();
  const TIMEOUT_MS = 60000; // 60 second timeout
  const check = async () => {
    // Timeout check
    if (Date.now() - startTime > TIMEOUT_MS) {
      const el = document.getElementById(thinkId);
      if (el) el.remove();
      addMessage('system', 'Response timed out. Emo might be busy thinking...');
      document.getElementById('sendBtn').disabled = false;
      return;
    }
    try {
      const r = await fetch('/api/chat/response');
      const data = await r.json();
      if (data.ready) {
        const el = document.getElementById(thinkId);
        if (el) el.remove();
        addMessage('emo', data.response);
        document.getElementById('sendBtn').disabled = false;
        return;
      }
    } catch(e) {}
    setTimeout(check, 500);
  };
  check();
}

function addMessage(type, text) {
  const msgs = document.getElementById('chatMessages');
  const div = document.createElement('div');
  div.className = 'msg ' + type;
  const sender = type === 'user' ? 'You' : 'Emo';
  div.innerHTML = '<span class="sender">' + sender + '</span>' + escapeHtml(text);
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function escapeHtml(text) {
  const d = document.createElement('div');
  d.textContent = text;
  return d.innerHTML;
}

document.getElementById('chatInput').addEventListener('keydown', e => {
  if (e.key === 'Enter') sendMessage();
});

loadConfig();
</script>
</body>
</html>
"""


# --- SELF TEST ---
if __name__ == "__main__":
    import queue

    test_queue = queue.PriorityQueue()
    counter = [0]

    def test_put_event(priority, event_type, event_data):
        counter[0] += 1
        test_queue.put((priority, counter[0], event_type, event_data))
        print(f"[TEST] Event: {event_type} → {event_data}")

    mode = {"mode": "NORMAL"}

    print("=== CONTROL PANEL SELF TEST ===")
    print("Open http://127.0.0.1:5123 in your browser")
    print("Press Ctrl+C to exit.\n")

    panel = ControlPanel(test_queue, test_put_event, mode)
    panel.run()
