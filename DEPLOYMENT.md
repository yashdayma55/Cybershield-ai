# CyberShield AI – Deployment Guide

Step-by-step deployment per AS1 Implementation Plan.

## Phase 1: Environment Setup & Security

### 1.1 Get API Keys

1. **ASI:One API Key** (required for LLM)
   - Sign up at [asi1.ai](https://asi1.ai/)
   - Go to Developer → API Keys → Create New
   - Copy the key and store securely

2. **Agentverse API Key** (optional, for uAgent mailbox)
   - Get from [Agentverse](https://agentverse.ai/) if deploying the chat agent
   - Used for mailbox connection when running as Background Worker

3. **Agent Seed Phrase** (for uAgents identity)
   - Generate or use a 12-word seed phrase
   - Store securely; used for agent identity in Fetch.ai ecosystem

### 1.2 Configure Local Environment

```powershell
cd "d:\python_files\CyberShield ai"
copy .env.example .env
# Edit .env and add:
# ASI_API_KEY=your_key_here
# AGENT_SEED_PHRASE=your twelve word seed phrase
# ILABS_AGENTVERSE_API_KEY=optional_for_agentverse
```

## Phase 2: Local Development

### 2.1 Run Pipeline

```powershell
python -m cybershield.cli run
# Output: Report written to data\output\report.md
```

### 2.2 Run API Server

```powershell
uvicorn cybershield.api.main:app --reload --port 8000
# Visit http://localhost:8000/docs for Swagger UI
# POST /analyze to upload files and get report
```

### 2.3 Run uAgent (Chat Agent)

```powershell
python app.py
# Agent starts on port 8001
# Use Agent Inspector link in logs to connect to Agentverse mailbox
# Then chat via ASI:One chat or Inspector
```

## Phase 3: Docker Deployment

### 3.1 Build and Run Pipeline

```powershell
# Set ASI_API_KEY for summarizer
$env:ASI_API_KEY = "your_key"
docker compose up pipeline
# Report in ./data/output/report.md
```

### 3.2 Run API + Agent

```powershell
docker compose up api agent
# API: http://localhost:8000
# Agent: port 8001 (mailbox)
```

## Phase 4: Deploy to Render

### 4.1 Prepare Repository

1. Push project to GitHub
2. Ensure `render.yaml` is in the root
3. Do NOT commit `.env` (add to .gitignore)

### 4.2 Create Render Background Worker

1. Go to [render.com](https://render.com/) → New → Background Worker
2. Connect your GitHub repo
3. **Build Command:** `pip install -r requirements.txt`
4. **Start Command:** `python app.py`
5. **Environment Variables:**
   - `ASI_API_KEY` (required)
   - `AGENT_SEED_PHRASE` (required)
   - `ILABS_AGENTVERSE_API_KEY` (optional)

### 4.3 Post-Deploy

- Open Render logs and find the **Agent Inspector** link
- Visit Inspector and connect mailbox
- Agent is now reachable via ASI:One Chat

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ASI_API_KEY is required` | Add key to `.env` or environment |
| Summarizer fails | Verify ASI:One API key at asi1.ai |
| Agent not receiving messages | Connect mailbox via Inspector link |
| Docker build fails | Ensure Python 3.10+ base image |
