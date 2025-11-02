"""Cross-verification of detections with cadastral parcels."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class VerificationJobConfig:
    cadastral_path: Path
    parcel_id_field: str
    buffer_meters: float


def load_cadastral_layer(config: VerificationJobConfig) -> gpd.GeoDataFrame:
    cadastral = gpd.read_file(config.cadastral_path)
    if cadastral.empty:
        raise ValueError(f"Cadastral layer {config.cadastral_path} is empty")
    if cadastral.crs is None:
        raise ValueError("Cadastral layer missing CRS information")
    return cadastral.to_crs("EPSG:4326")


def verify_detections(
    detections: gpd.GeoDataFrame,
    cadastral: gpd.GeoDataFrame,
    config: VerificationJobConfig,
) -> gpd.GeoDataFrame:
    LOGGER.info("Verifying %d detections against cadastral layer", len(detections))
    detections = detections.copy()
    detections["geometry"] = detections.geometry.buffer(config.buffer_meters / 111_139)  # Rough meters to degrees

    joined = gpd.sjoin(detections, cadastral, predicate="intersects", how="left")
    joined["status"] = joined[config.parcel_id_field].isna().map({True: "unauthorized", False: "authorized"})
    return joined
