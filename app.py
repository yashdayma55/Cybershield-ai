"""CyberShield AI - Render / Background Worker entry point.

Run: python app.py
For Render: Build command = pip install -r requirements.txt
            Start command = python app.py

Environment: OPENAI_API_KEY (or ASI_API_KEY), AGENT_SEED_PHRASE, ILABS_AGENTVERSE_API_KEY (optional)
"""

from cybershield.agents.chat_agent import run_agent

if __name__ == "__main__":
    run_agent()
