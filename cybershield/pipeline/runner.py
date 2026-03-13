"""Pipeline runner - orchestrates Ingestor → Summarizer → Prioritizer → Formatter."""

from pathlib import Path

from cybershield.config import settings
from .ingestor import IngestorAgent
from .summarizer import SummarizerAgent
from .prioritizer import PrioritizerAgent
from .formatter import FormatterAgent


def run_pipeline(input_dir: Path | None = None) -> Path:
    """Run full multi-agent pipeline and return final report path."""
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    settings.INPUT_DIR.mkdir(parents=True, exist_ok=True)
    settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    input_dir = input_dir or settings.INPUT_DIR

    ingestor = IngestorAgent(input_dir=input_dir)
    summarizer = SummarizerAgent()
    prioritizer = PrioritizerAgent()
    formatter = FormatterAgent()

    ingestor.run()
    summarizer.run()
    prioritizer.run()
    return formatter.run()
