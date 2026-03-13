"""FastAPI app for CyberShield AI - REST and health endpoints."""

from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from pydantic import BaseModel

from cybershield.config import settings
from cybershield.extension.analyzer import analyze_url
from cybershield.llm import ASIClient
from cybershield.pipeline import run_pipeline

app = FastAPI(
    title="CyberShield AI API",
    description="Agentic Security Intelligence Platform on AS1 Ecosystem",
    version="0.1.0",
)

# CORS: allow browser extension and localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Extension uses chrome-extension://; local dev uses various origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Chat system prompt (same as agent)
CHAT_SYSTEM_PROMPT = """You are CyberShield AI, a security intelligence assistant.
You help users with:
- Threat analysis and vulnerability assessment
- Security best practices and recommendations
- Incident response guidance
- Security awareness and education

Answer clearly and professionally. If asked about non-security topics,
politely redirect to security-relevant aspects or explain you specialize in cybersecurity."""

_CHAT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>CyberShield AI - Chat</title>
  <style>
    * { box-sizing: border-box; }
    body { font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 20px; background: #0f172a; color: #e2e8f0; min-height: 100vh; }
    .container { max-width: 700px; margin: 0 auto; }
    h1 { color: #38bdf8; margin-bottom: 8px; }
    .subtitle { color: #94a3b8; font-size: 14px; margin-bottom: 24px; }
    #messages { background: #1e293b; border-radius: 12px; padding: 16px; min-height: 300px; max-height: 450px; overflow-y: auto; margin-bottom: 16px; }
    .msg { margin-bottom: 12px; padding: 10px 14px; border-radius: 8px; max-width: 85%; }
    .msg.user { background: #0ea5e9; color: white; margin-left: auto; }
    .msg.assistant { background: #334155; }
    .msg .role { font-size: 11px; opacity: 0.8; margin-bottom: 4px; }
    form { display: flex; gap: 8px; }
    input { flex: 1; padding: 12px 16px; border: 1px solid #475569; border-radius: 8px; background: #1e293b; color: #e2e8f0; font-size: 15px; }
    input:focus { outline: none; border-color: #38bdf8; }
    button { padding: 12px 24px; background: #0ea5e9; color: white; border: none; border-radius: 8px; font-weight: 600; cursor: pointer; }
    button:hover { background: #0284c7; }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
    .links { margin-top: 20px; font-size: 13px; }
    .links a { color: #38bdf8; text-decoration: none; }
    .links a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="container">
    <h1>CyberShield AI</h1>
    <p class="subtitle">Security intelligence assistant – ask about threats, vulnerabilities, and best practices.</p>
    <div id="messages"></div>
    <form id="form">
      <input id="input" type="text" placeholder="Ask about security..." autocomplete="off" />
      <button type="submit" id="btn">Send</button>
    </form>
    <p class="links">
      <a href="/docs">API Docs</a> · <a href="/health">Health</a>
    </p>
  </div>
  <script>
    const messages = document.getElementById('messages');
    const form = document.getElementById('form');
    const input = document.getElementById('input');
    const btn = document.getElementById('btn');

    function addMsg(role, text) {
      const div = document.createElement('div');
      div.className = 'msg ' + role;
      div.innerHTML = '<div class="role">' + role + '</div>' + escapeHtml(text);
      messages.appendChild(div);
      messages.scrollTop = messages.scrollHeight;
    }

    function escapeHtml(s) {
      const div = document.createElement('div');
      div.textContent = s;
      return div.innerHTML.replace(/\\n/g, '<br>');
    }

    form.onsubmit = async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = '';
      addMsg('user', text);
      btn.disabled = true;
      try {
        const res = await fetch('/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Request failed');
        addMsg('assistant', data.response);
      } catch (err) {
        addMsg('assistant', 'Error: ' + err.message);
      }
      btn.disabled = false;
    };
  </script>
</body>
</html>"""


class ChatRequest(BaseModel):
    """Request body for chat endpoint."""

    message: str


class ExtensionCheckRequest(BaseModel):
    """Request from browser extension for activity check."""

    url: str
    activity_type: str = "navigation"  # navigation, link_click, password_submit, etc.
    page_title: str | None = None


@app.get("/")
def root():
    """Redirect root to chat UI."""
    return RedirectResponse(url="/chat")


@app.get("/chat", response_class=HTMLResponse)
def chat_page():
    """Serve the CyberShield AI chat interface (no Agentverse/Inspector needed)."""
    return _CHAT_HTML


@app.post("/chat")
def chat(req: ChatRequest) -> dict:
    """Send a message to CyberShield AI and get a response."""
    try:
        settings.validate()
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    client = ASIClient()
    try:
        response = client.chat(
            messages=[
                {"role": "system", "content": CHAT_SYSTEM_PROMPT},
                {"role": "user", "content": req.message},
            ],
            max_tokens=2048,
        )
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM error: {e}")


@app.post("/extension/check")
def extension_check(req: ExtensionCheckRequest) -> dict:
    """Check URL/activity for security risks. Used by the browser extension."""
    result = analyze_url(req.url, req.activity_type, req.page_title)
    return result


@app.get("/health")
def health() -> dict:
    """Health check for load balancers and monitoring."""
    return {"status": "ok", "service": "cybershield-ai"}


@app.post("/analyze")
def analyze(files: list[UploadFile] = File(...)) -> dict:
    """Upload files, run pipeline, return report path."""
    input_dir = settings.INPUT_DIR
    input_dir.mkdir(parents=True, exist_ok=True)

    for f in files:
        if f.filename and f.filename.endswith((".txt", ".log", ".md")):
            path = input_dir / f.filename
            content = f.file.read()
            path.write_bytes(content)

    report_path = run_pipeline(input_dir=input_dir)
    return {"report_path": str(report_path)}


@app.get("/report")
def get_report() -> FileResponse:
    """Download latest report."""
    report_path = settings.OUTPUT_DIR / "report.md"
    if not report_path.exists():
        return FileResponse(status_code=404, path="")
    return FileResponse(report_path, filename="report.md", media_type="text/markdown")
