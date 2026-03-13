"""Prioritizer Agent - Scores urgency via keyword logic.

No LLM required. Uses shared volume access.
"""

from pathlib import Path

from cybershield.config import settings


# Threat/urgency keywords for scoring
CRITICAL_KEYWORDS = {"critical", "urgent", "exploit", "breach", "ransomware", "zero-day"}
HIGH_KEYWORDS = {"high", "vulnerability", "attack", "malware", "phishing", "CVE"}
MEDIUM_KEYWORDS = {"medium", "alert", "suspicious", "warning"}


class PrioritizerAgent:
    """Agent 3: Scores urgency based on keyword logic."""

    def __init__(self, input_file: Path | None = None):
        self.input_file = input_file or (settings.DATA_DIR / "summary.txt")
        self.output_file = settings.DATA_DIR / "prioritized.txt"

    def _score(self, text: str) -> tuple[int, str]:
        lower = text.lower()
        if any(kw in lower for kw in CRITICAL_KEYWORDS):
            return 3, "CRITICAL"
        if any(kw in lower for kw in HIGH_KEYWORDS):
            return 2, "HIGH"
        if any(kw in lower for kw in MEDIUM_KEYWORDS):
            return 1, "MEDIUM"
        return 0, "LOW"

    def run(self) -> Path:
        """Score and tag summary with priority."""
        content = self.input_file.read_text(encoding="utf-8", errors="ignore")
        score, level = self._score(content)
        output = f"[{level}] Priority Score: {score}\n\n{content}"
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.output_file.write_text(output, encoding="utf-8")
        return self.output_file
