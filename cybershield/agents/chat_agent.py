"""CyberShield AI - uAgent using chat protocol.

Security-focused assistant that answers questions about cybersecurity,
threat analysis, and best practices. Supports OpenAI or ASI:One.
"""

from datetime import datetime
from uuid import uuid4
import os

from dotenv import load_dotenv
from openai import OpenAI
from uagents import Context, Protocol, Agent
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

load_dotenv()


def _build_openai_client():
    """Build OpenAI client from env - OpenAI or ASI:One."""
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ASI_API_KEY")
    if os.getenv("OPENAI_API_KEY"):
        return OpenAI(api_key=api_key), os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return (
        OpenAI(
            api_key=api_key,
            base_url=os.getenv("ASI_BASE_URL", "https://api.asi1.ai/v1"),
        ),
        os.getenv("ASI_MODEL", "asi1"),
    )


_client, _model = _build_openai_client()

agent = Agent(
    name="CyberShield-AI",
    seed=os.getenv("AGENT_SEED_PHRASE", "cybershield-ai-security-agent"),
    port=8001,
    endpoint=["http://127.0.0.1:8001/submit"],  # Required for Local Agent Inspector
    publish_agent_details=True,
    handle_messages_concurrently=True,
)

protocol = Protocol(spec=chat_protocol_spec)

SYSTEM_PROMPT = """You are CyberShield AI, a security intelligence assistant.
You help users with:
- Threat analysis and vulnerability assessment
- Security best practices and recommendations
- Incident response guidance
- Security awareness and education

Answer clearly and professionally. If asked about non-security topics,
politely redirect to security-relevant aspects or explain you specialize in cybersecurity."""


@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    """Process incoming chat message: acknowledge, query LLM, respond."""
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id),
    )

    text = ""
    for item in msg.content:
        if isinstance(item, TextContent):
            text += item.text

    response = "I'm unable to process that at the moment. Please try again later."
    try:
        r = _client.chat.completions.create(
            model=_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            max_tokens=2048,
        )
        response = str(r.choices[0].message.content)
    except Exception:
        ctx.logger.exception("Error querying LLM")

    await ctx.send(
        sender,
        ChatMessage(
            timestamp=datetime.utcnow(),
            msg_id=uuid4(),
            content=[
                TextContent(type="text", text=response),
                EndSessionContent(type="end-session"),
            ],
        ),
    )


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    """Handle acknowledgements (e.g., read receipts)."""
    pass


agent.include(protocol, publish_manifest=True)


def run_agent():
    """Entry point for running the agent (e.g. python -m cybershield.agents.chat_agent)."""
    agent.run()


if __name__ == "__main__":
    run_agent()
