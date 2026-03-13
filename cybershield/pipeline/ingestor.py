"""Ingestor Agent - Combines raw files into ingested.txt.

No LLM required. Reads from /data/input, writes to shared volume.
"""

from pathlib import Path

from cybershield.config import settings


class IngestorAgent:
    """Agent 1: Ingests raw files into a single text file."""

    def __init__(self, input_dir: Path | None = None):
        self.input_dir = Path(input_dir or settings.INPUT_DIR)
        self.output_file = settings.DATA_DIR / "ingested.txt"

    def run(self) -> Path:
        """Read all text files from input and combine into ingested.txt."""
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

        parts: list[str] = []
        for path in sorted(self.input_dir.glob("**/*")):
            if path.is_file() and path.suffix.lower() in {".txt", ".log", ".md"}:
                try:
                    parts.append(f"--- {path.name} ---\n{path.read_text(encoding='utf-8', errors='ignore')}")
                except Exception:
                    continue

        content = "\n\n".join(parts) if parts else "No input files found."
        self.output_file.write_text(content, encoding="utf-8")
        return self.output_file
