"""Generate markdown report summarizing detections."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import geopandas as gpd

from src.utils.config_loader import load_project_config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate evaluation summary")
    parser.add_argument("--config", default="config/project.yaml")
    parser.add_argument("--alerts", default="data/detections/verified_detections.geojson")
    parser.add_argument("--output", default="reports/evaluation.md")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_project_config(args.config)
    alerts_path = Path(args.alerts)
    output_path = Path(args.output)

    if not alerts_path.exists():
        raise FileNotFoundError("Verified detections file missing. Run verification first.")

    alerts = gpd.read_file(alerts_path)
    unauthorized = alerts[alerts["status"] == "unauthorized"]
    authorized = alerts[alerts["status"] == "authorized"]

    lines = [
        f"# Evaluation Log\n",
        f"Generated: {datetime.utcnow().isoformat()}Z\n",
        f"Total detections: {len(alerts)}\n",
        f"Unauthorized detections: {len(unauthorized)}\n",
        f"Authorized detections: {len(authorized)}\n",
    ]

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report written to {output_path}")


if __name__ == "__main__":
    main()
