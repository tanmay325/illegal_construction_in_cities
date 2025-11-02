"""Inference helpers for YOLOv8 detectors."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

from ultralytics import YOLO

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class DetectionResult:
    bbox: tuple[float, float, float, float]
    confidence: float
    class_name: str


@dataclass(slots=True)
class InferenceJobConfig:
    weights: Path
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    max_detections: int = 300


class YoloDetector:
    def __init__(self, config: InferenceJobConfig):
        self.config = config
        self.model = YOLO(str(config.weights))

    def predict(self, image_path: Path) -> List[DetectionResult]:
        LOGGER.debug("Running inference on %s", image_path)
        results = self.model.predict(
            source=str(image_path),
            conf=self.config.confidence_threshold,
            iou=self.config.iou_threshold,
            max_det=self.config.max_detections,
            verbose=False,
        )
        detections: List[DetectionResult] = []
        for result in results:
            names = result.names
            for box in result.boxes:
                xyxy = box.xyxy.cpu().numpy().astype(float).tolist()[0]
                conf = float(box.conf.cpu().numpy())
                class_id = int(box.cls.cpu().numpy())
                detections.append(
                    DetectionResult(
                        bbox=(xyxy[0], xyxy[1], xyxy[2], xyxy[3]),
                        confidence=conf,
                        class_name=names[class_id],
                    )
                )
        LOGGER.debug("Found %d detections for %s", len(detections), image_path)
        return detections

    def batch_predict(self, image_paths: Iterable[Path]) -> dict[Path, List[DetectionResult]]:
        return {path: self.predict(path) for path in image_paths}
