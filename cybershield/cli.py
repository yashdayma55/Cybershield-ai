"""CLI for CyberShield AI."""

import argparse
from pathlib import Path

from .config import settings
from .pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="CyberShield AI – Agentic Security Platform")
    sub = parser.add_subparsers(dest="cmd", help="Command")

    # run pipeline
    p_run = sub.add_parser("run", help="Run multi-agent pipeline")
    p_run.add_argument("--input", type=Path, default=None, help="Input directory")
    p_run.set_defaults(cmd="run")

    args = parser.parse_args()

    if args.cmd == "run":
        try:
            report = run_pipeline(input_dir=args.input)
            print(f"Report written to: {report}")
        except ValueError as e:
            print(f"Error: {e}")
            print("Add OPENAI_API_KEY or ASI_API_KEY to .env - see .env.example")
