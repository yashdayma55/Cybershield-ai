"""Summarizer Agent - Distills key points via ASI:One API.

Uses asi1-mini for balanced speed/performance.
"""

from pathlib import Path

from cybershield.config import settings
from cybershield.llm import ASIClient


class SummarizerAgent:
    """Agent 2: Summarizes ingested content via ASI:One LLM."""

    def __init__(self, input_file: Path | None = None):
        self.input_file = input_file or (settings.DATA_DIR / "ingested.txt")
        self.output_file = settings.DATA_DIR / "summary.txt"
        self.client = ASIClient()

    def run(self) -> Path:
        """Summarize ingested text and write to summary.txt."""
        settings.validate()
        content = self.input_file.read_text(encoding="utf-8", errors="ignore")
        if not content.strip():
            self.output_file.write_text("No content to summarize.", encoding="utf-8")
            return self.output_file

        summary = self.client.summarize(content)
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.output_file.write_text(summary, encoding="utf-8")
        return self.output_file
