# CyberShield AI

<p align="center">
  <strong>🛡️ Agentic Security Intelligence Platform</strong>
</p>

<p align="center">
  Real-time threat detection, security analysis, and intelligent browsing protection.
</p>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Project](#running-the-project)
- [API Reference](#api-reference)
- [Browser Extension](#browser-extension)
- [Pipeline](#pipeline)
- [uAgents Chat Agent](#uagents-chat-agent)
- [Project Structure](#project-structure)
- [Docker](#docker)
- [Deployment](#deployment)
- [Environment Variables](#environment-variables)
- [Security & Privacy](#security--privacy)
- [License](#license)

---

## Overview

**CyberShield AI** is a security intelligence platform that combines:

- **AI-powered chat** – Ask questions about threats, vulnerabilities, and best practices
- **Browser extension** – Live monitoring of your browsing with real-time alerts for risky actions
- **File analysis pipeline** – Ingest, summarize, prioritize, and format security reports
- **uAgents integration** – Fetch.ai ecosystem compatibility for decentralized agent workflows

The platform uses **OpenAI** (or **ASI:One**) for LLM capabilities and provides multiple interfaces: REST API, web chat, Chrome extension, and CLI.

---

## Features

### Core Capabilities

| Feature | Description |
|---------|-------------|
| **Security Chat** | AI assistant for threat analysis, incident response, and security best practices |
| **Live Browser Protection** | Chrome extension monitors URLs, links, and form submissions; blocks high-risk actions |
| **File Analysis Pipeline** | Multi-agent pipeline: Ingestor → Summarizer → Prioritizer → Formatter |
| **REST API** | FastAPI with OpenAPI docs, health checks, and file upload endpoints |
| **uAgents Chat Agent** | Fetch.ai–compatible agent for Agentverse (optional) |

### LLM Support

- **OpenAI** (recommended) – `gpt-4o-mini`, `gpt-4o`, etc.
- **ASI:One** – `asi1`, `asi1-mini`, `asi1-extended`, `asi1-fast`

### Browser Extension Alerts

- HTTP (non-HTTPS) on non-localhost
- URLs using IP addresses (potential phishing)
- Suspicious URL patterns (typosquatting, fake login pages)
- Long or deeply nested subdomains
- Page title vs. domain mismatch (impersonation)
- Login and payment form submission checks

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           CyberShield AI Architecture                             │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                   │
│   ┌──────────────┐     ┌──────────────┐     ┌──────────────────────────────────┐ │
│   │   Browser    │     │  REST API    │     │  Multi-Agent Pipeline             │ │
│   │  Extension   │────▶│  (FastAPI)   │◀────│  Ingestor → Summarizer            │ │
│   │  (Chrome)    │     │  Port 8000   │     │  → Prioritizer → Formatter        │ │
│   └──────────────┘     └──────┬───────┘     └──────────────────────────────────┘ │
│          │                    │                                                    │
│          │                    │  ┌─────────────┐                                   │
│          │                    └─▶│  OpenAI /   │                                   │
│          │                       │  ASI:One    │                                   │
│          │                       └─────────────┘                                   │
│          │                                                                         │
│   ┌──────▼───────┐                                                                │
│   │  uAgents     │  (Optional – Agentverse)                                        │
│   │  Chat Agent  │  Port 8001                                                      │
│   └──────────────┘                                                                │
│                                                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Prerequisites

- **Python 3.11 or 3.12** (3.14 not supported due to uAgents/Pydantic)
- **OpenAI API key** (or ASI:One key)
- **Chrome** (for the browser extension)
- **Docker** (optional, for containerized deployment)

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yashdayma55/Cybershield-ai.git
cd Cybershield-ai
```

### 2. Create Virtual Environment

```bash
python -m venv venv
# Windows
.\venv\Scripts\Activate.ps1
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configuration

### 1. Copy Environment Template

```bash
cp .env.example .env
```

### 2. Edit `.env` with Your Credentials

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes* | OpenAI API key from [platform.openai.com](https://platform.openai.com/) |
| `AGENT_SEED_PHRASE` | For agent | Any secret phrase for uAgents identity (e.g., `my-secret-agent-phrase`) |
| `ASI_API_KEY` | Yes* | Alternative to OpenAI; from [asi1.ai](https://asi1.ai/) |
| `ILABS_AGENTVERSE_API_KEY` | No | For Agentverse mailbox (optional) |

*Use either `OPENAI_API_KEY` or `ASI_API_KEY`.

---

## Running the Project

### Option A: REST API (Recommended – Includes Chat)

```bash
python -m uvicorn cybershield.api.main:app --reload
```

- **API:** http://127.0.0.1:8000  
- **Chat UI:** http://127.0.0.1:8000/chat  
- **Docs:** http://127.0.0.1:8000/docs  

### Option B: Pipeline (File Analysis)

```bash
python -m cybershield.cli run
```

Runs the full pipeline on files in `data/input/`. Output: `data/output/report.md`.

### Option C: uAgents Chat Agent

```bash
python app.py
```

Starts the uAgents agent on port 8001 (for Agentverse integration).

---

## API Reference

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Redirects to `/chat` |
| GET | `/chat` | Chat UI (HTML) |
| POST | `/chat` | Send message, get AI response |
| GET | `/health` | Health check |
| POST | `/analyze` | Upload files, run pipeline, return report path |
| GET | `/report` | Download latest report |
| POST | `/extension/check` | Extension: check URL/activity for risks |

### Example: Check URL (Extension)

```bash
curl -X POST http://127.0.0.1:8000/extension/check \
  -H "Content-Type: application/json" \
  -d '{"url": "http://example.com", "activity_type": "navigation"}'
```

Response:
```json
{
  "safe": false,
  "risk_level": "medium",
  "message": "This site uses HTTP (not HTTPS). Your data may be exposed.",
  "alert": true
}
```

---

## Browser Extension

### Setup

1. **Start the API** (required):
   ```bash
   python -m uvicorn cybershield.api.main:app --reload
   ```

2. **Load extension in Chrome**:
   - Open `chrome://extensions/`
   - Enable **Developer mode**
   - Click **Load unpacked**
   - Select the `extension` folder

3. **Verify**:
   - Click the CyberShield icon → **Check connection** → Should show "✓ Connected"

### What It Monitors

- **Page load** – Checks the current URL when you visit a page
- **External links** – Validates links before navigation; blocks high-risk
- **Forms** – Intercepts login and payment form submissions; blocks risky submits

### Extension Files

| File | Purpose |
|------|---------|
| `extension/manifest.json` | Extension manifest (Manifest V3) |
| `extension/background.js` | Service worker, API communication |
| `extension/content.js` | Page monitoring, link/form interception |
| `extension/popup.html` | Popup UI |
| `extension/popup.js` | Popup logic |

---

## Pipeline

The pipeline processes security-related files (`.txt`, `.log`, `.md`):

1. **Ingestor** – Reads files from input directory
2. **Summarizer** – Uses LLM to extract key threats and insights
3. **Prioritizer** – Scores and ranks items
4. **Formatter** – Outputs Markdown report

### Usage

```bash
# Run pipeline (uses data/input by default)
python -m cybershield.cli run

# Or via API: POST /analyze with file uploads
```

---

## uAgents Chat Agent

The uAgents agent runs separately and integrates with the Fetch.ai ecosystem:

- **Port:** 8001  
- **Inspector:** Link printed in terminal (may require CORS workaround for local testing)

For local chat, use the API’s `/chat` instead.

---

## Project Structure

```
Cybershield-ai/
├── cybershield/              # Core Python package
│   ├── api/
│   │   └── main.py           # FastAPI app, chat, extension endpoints
│   ├── agents/
│   │   └── chat_agent.py     # uAgents chat agent
│   ├── extension/
│   │   └── analyzer.py       # URL/activity risk analyzer
│   ├── llm/
│   │   └── client.py         # OpenAI/ASI:One client
│   ├── pipeline/
│   │   ├── ingestor.py
│   │   ├── summarizer.py
│   │   ├── prioritizer.py
│   │   ├── formatter.py
│   │   └── runner.py
│   └── config.py             # Settings
├── extension/                # Browser extension
│   ├── manifest.json
│   ├── background.js
│   ├── content.js
│   ├── popup.html
│   ├── popup.js
│   └── icons/
├── app.py                    # uAgents entry point
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── render.yaml               # Render deployment
```

---

## Docker

### Run with Docker Compose

```bash
docker compose up --build
```

Services:

- **api** – Port 8000  
- **agent** – Port 8001  
- **pipeline** – Runs once, outputs to shared volume  

---

## Deployment

### Render

1. Connect GitHub repo
2. Configure environment variables in Render dashboard
3. Use `render.yaml` for build/start commands

### Environment Variables (Production)

Set `OPENAI_API_KEY` (or `ASI_API_KEY`), `AGENT_SEED_PHRASE`, and optionally `ILABS_AGENTVERSE_API_KEY`.

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | — | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model |
| `ASI_API_KEY` | — | ASI:One API key |
| `ASI_BASE_URL` | `https://api.asi1.ai/v1` | ASI:One base URL |
| `ASI_MODEL` | `asi1-mini` | ASI:One model |
| `AGENT_SEED_PHRASE` | — | uAgents identity seed |
| `ILABS_AGENTVERSE_API_KEY` | — | Agentverse mailbox (optional) |
| `DATA_DIR` | `data` | Data directory |

---

## Security & Privacy

- **`.env`** – Never commit; contains API keys and secrets
- **Extension** – Sends only URLs and activity types to your local API; no form data or passwords
- **API** – Runs locally by default; no data is sent to third parties except the LLM provider (OpenAI/ASI:One)

---

## Quick Start Summary

```bash
# 1. Setup
git clone https://github.com/yashdayma55/Cybershield-ai.git
cd Cybershield-ai
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with OPENAI_API_KEY and AGENT_SEED_PHRASE

# 2. Run API + Chat
python -m uvicorn cybershield.api.main:app --reload

# 3. Open browser
# http://127.0.0.1:8000/chat

# 4. (Optional) Load extension
# chrome://extensions/ → Load unpacked → select extension/
```

---

## License

MIT License. See [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>CyberShield AI</strong> · Built with FastAPI, OpenAI, and uAgents
</p>
