"""LLM client for CyberShield AI - supports OpenAI and ASI:One.

Uses the OpenAI SDK. With OPENAI_API_KEY, talks to api.openai.com.
With ASI_API_KEY, talks to ASI:One (api.asi1.ai).
"""

from openai import OpenAI

from cybershield.config import settings


class ASIClient:
    """LLM client - supports OpenAI or ASI:One (OpenAI-compatible)."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ):
        self.api_key = api_key or (settings.OPENAI_API_KEY or settings.ASI_API_KEY)
        use_openai = bool(settings.OPENAI_API_KEY and not api_key)

        if base_url is not None:
            self.base_url = base_url
            use_openai = False
        elif use_openai:
            self.base_url = None  # Use OpenAI default
        else:
            self.base_url = settings.ASI_BASE_URL

        self.model = model or (settings.OPENAI_MODEL if use_openai else settings.ASI_MODEL)

        kw: dict = {"api_key": self.api_key}
        if self.base_url:
            kw["base_url"] = self.base_url
        self._client = OpenAI(**kw)

    def chat(
        self,
        messages: list[dict],
        *,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False,
    ):
        """Create a chat completion."""
        resp = self._client.chat.completions.create(
            model=model or self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
        )
        if stream:
            return resp
        return resp.choices[0].message.content

    def summarize(self, text: str, max_tokens: int = 512) -> str:
        """Summarize text using the configured LLM."""
        return self.chat(
            messages=[
                {"role": "system", "content": "You are a security analyst. Summarize the following text concisely, highlighting key threats and recommendations."},
                {"role": "user", "content": text[:32000]},
            ],
            max_tokens=max_tokens,
        )
