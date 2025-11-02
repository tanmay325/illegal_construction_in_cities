"""Command-line pipeline entry point."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import geopandas as gpd

from src.pipeline_components.orchestrator import PipelineOrchestrator
from src.utils.config_loader import load_project_config, load_settings
from src.utils.geoutils import AffineTransform
from src.utils.logging import configure_logging

LOGGER = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Illegal construction detection pipeline")
    parser.add_argument("step", choices=["download", "preprocess", "train", "inference", "verify", "alerts"])
    parser.add_argument("--config", default="config/project.yaml", help="Path to project config")
    parser.add_argument("--settings", default=None, help="Path to secrets/settings yaml")
    parser.add_argument("--weights", default=None, help="Weights path for inference")
    parser.add_argument("--tiles", default=None, help="Directory of tiles for inference")
    parser.add_argument("--transform", default=None, help="JSON file describing affine transform")
    return parser.parse_args()


def load_affine(transform_path: str | None) -> AffineTransform:
    if transform_path is None:
        raise ValueError("Transform metadata required for verification step")
    data = Path(transform_path).read_text(encoding="utf-8")
    params = json.loads(data)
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
    configure_logging(config.raw.get("logging", {}).get("level", "INFO"), Path(config.raw.get("logging", {}).get("directory", "logs")))

    orchestrator = PipelineOrchestrator(config=config, settings=settings)

    if args.step == "download":
        orchestrator.download_imagery()
    elif args.step == "preprocess":
        orchestrator.preprocess_imagery()
    elif args.step == "train":
        orchestrator.train_detector()
    elif args.step == "inference":
        weights = Path(args.weights) if args.weights else Path(config.paths.models) / "best.pt"
        orchestrator.run_inference(weights=weights, tiles=Path(args.tiles).glob("*.png") if args.tiles else None)
    elif args.step == "verify":
        weights = Path(args.weights) if args.weights else Path(config.paths.models) / "best.pt"
        detections = orchestrator.run_inference(weights=weights)
        transform = load_affine(args.transform)
        orchestrator.verify(detections, transform)
    elif args.step == "alerts":
        detections_path = Path(config.paths.detections) / "verified_detections.geojson"
        data = gpd.read_file(detections_path)
        orchestrator.export_alerts_json(data)
    else:
        LOGGER.error("Unknown step: %s", args.step)


if __name__ == "__main__":
    main()
