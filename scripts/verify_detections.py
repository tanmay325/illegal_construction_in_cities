"""Cross-verify detections against cadastral parcels."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd

from src.pipeline_components.orchestrator import PipelineOrchestrator
from src.utils.config_loader import load_project_config, load_settings
from src.utils.geoutils import AffineTransform
from src.utils.logging import configure_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verify detections")
    parser.add_argument("--config", default="config/project.yaml")
    parser.add_argument("--settings", default=None)
    parser.add_argument("--weights", default=None)
    parser.add_argument("--transform", required=True, help="JSON file with affine parameters")
    return parser.parse_args()


def load_transform(path: str) -> AffineTransform:
    params = json.loads(Path(path).read_text(encoding="utf-8"))
    return AffineTransform(
        x_origin=params["x_origin"],
        y_origin=params["y_origin"],
        x_pixel_size=params["x_pixel_size"],
        y_pixel_size=params["y_pixel_size"],
    )


def main() -> None:
    args = parse_args()
    config = load_project_config(args.config)
    settings = load_settings(args.settings)
    log_dir = Path(config.raw.get("logging", {}).get("directory", "logs"))
    configure_logging(config.raw.get("logging", {}).get("level", "INFO"), log_dir)

    orchestrator = PipelineOrchestrator(config=config, settings=settings)
    weights_path = Path(args.weights) if args.weights else Path(config.paths.models) / "best.pt"
    detections = orchestrator.run_inference(weights=weights_path)
    transform = load_transform(args.transform)
    verified = orchestrator.verify(detections, transform)
    orchestrator.export_alerts_json(verified)


if __name__ == "__main__":
    main()
