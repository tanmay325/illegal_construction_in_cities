"""Run preprocessing and tiling on downloaded imagery."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.pipeline_components.orchestrator import PipelineOrchestrator
from src.utils.config_loader import load_project_config, load_settings
from src.utils.logging import configure_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preprocess and tile imagery")
    parser.add_argument("--config", default="config/project.yaml")
    parser.add_argument("--settings", default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_project_config(args.config)
    settings = load_settings(args.settings)
    log_dir = Path(config.raw.get("logging", {}).get("directory", "logs"))
    configure_logging(config.raw.get("logging", {}).get("level", "INFO"), log_dir)

    orchestrator = PipelineOrchestrator(config=config, settings=settings)
    orchestrator.preprocess_imagery()


if __name__ == "__main__":
    main()
