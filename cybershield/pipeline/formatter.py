"""Formatter Agent - Produces Markdown report.

No LLM required. Final output write permission.
"""

from datetime import datetime
from pathlib import Path

from cybershield.config import settings


class FormatterAgent:
    """Agent 4: Formats prioritized content as Markdown report."""

    def __init__(self, input_file: Path | None = None):
        self.input_file = input_file or (settings.DATA_DIR / "prioritized.txt")
        self.output_file = settings.OUTPUT_DIR / "report.md"

    def run(self) -> Path:
        """Generate Markdown report."""
        content = self.input_file.read_text(encoding="utf-8", errors="ignore")
        report = f"""# CyberShield AI – Security Intelligence Report

**Generated:** {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}

---

{content}
"""
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.output_file.write_text(report, encoding="utf-8")
        return self.output_file
