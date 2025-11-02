"""Wrapper around the Google Earth Engine Python API."""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import ee

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class GEEConfig:
    collection: str
    area_of_interest: Path
    start_date: str
    end_date: str
    max_cloud_cover: int
    export_scale: int
    export_crs: str


class GEEClient:
    """Lightweight helper for exporting imagery through EE batch tasks."""

    def __init__(self, config: GEEConfig):
        self.config = config

    @staticmethod
    def initialize(service_account: Optional[str] = None, private_key_path: Optional[Path] = None) -> None:
        """Initialize the Earth Engine API."""

        if service_account and private_key_path:
            credentials = ee.ServiceAccountCredentials(service_account, str(private_key_path))
            ee.Initialize(credentials)
            LOGGER.info("Initialized Earth Engine with service account %s", service_account)
        else:
            ee.Initialize()
            LOGGER.info("Initialized Earth Engine with user credentials")

    def _load_aoi(self):
        data = json.loads(Path(self.config.area_of_interest).read_text(encoding="utf-8"))
        return ee.Geometry(data["features"][0]["geometry"]) if data.get("type") == "FeatureCollection" else ee.Geometry(data["geometry"]) if "geometry" in data else ee.Geometry(data)

    def _prepare_collection(self, area: ee.Geometry) -> ee.Image:
        collection = (
            ee.ImageCollection(self.config.collection)
            .filterBounds(area)
            .filterDate(self.config.start_date, self.config.end_date)
            .filter(ee.Filter.lte("CLOUD_COVER", self.config.max_cloud_cover))
            .sort("CLOUD_COVER")
        )
        image = collection.mosaic()
        LOGGER.info("Prepared image mosaic with %s bands", image.bandNames().size().getInfo())
        return image

    def export_image(self, destination: str, description: str, region: Optional[ee.Geometry] = None) -> ee.batch.Task:
        """Kick off an EE export to Google Drive or Cloud Storage."""

        area = region or self._load_aoi()
        image = self._prepare_collection(area)

        task = ee.batch.Export.image.toDrive(
            image=image,
            description=description,
            folder=destination,
            region=area,
            scale=self.config.export_scale,
            crs=self.config.export_crs,
            maxPixels=1_000_000_000,
        )
        task.start()
        LOGGER.info("Started export task %s", task.id)
        return task

    @staticmethod
    def wait_for_task(task: ee.batch.Task, poll_interval: int = 30) -> None:
        """Poll the batch task until completion."""

        while task.active():
            LOGGER.info("Task %s running...", task.id)
            time.sleep(poll_interval)
        status = task.status()
        state = status.get("state")
        if state != "COMPLETED":
            raise RuntimeError(f"Task {task.id} failed: {status}")
        LOGGER.info("Task %s completed", task.id)
