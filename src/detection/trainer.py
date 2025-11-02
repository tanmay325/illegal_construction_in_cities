"""YOLOv8 training orchestration."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from ultralytics import YOLO

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class TrainingJobConfig:
    model_name: str
    data_yaml: Path
    epochs: int = 100
    batch: int = 16
    img_size: int = 640
    augment: bool = True
    patience: int = 20
    val_split: float = 0.2
    pretrained: bool = True
    project_dir: Path = Path("models")


class YoloTrainer:
    def __init__(self, config: TrainingJobConfig):
        self.config = config
        self.model = YOLO(f"{config.model_name}.pt" if config.pretrained else config.model_name)

    def train(self, resume_checkpoint: Optional[Path] = None) -> Path:
        LOGGER.info("Starting YOLO training with config: %s", self.config)
        results = self.model.train(
            data=str(self.config.data_yaml),
            epochs=self.config.epochs,
            batch=self.config.batch,
            imgsz=self.config.img_size,
            project=str(self.config.project_dir),
            name="yolov8_illegal_construction",
            pretrained=self.config.pretrained,
            resume=resume_checkpoint is not None,
            ckpt=str(resume_checkpoint) if resume_checkpoint else None,
            patience=self.config.patience,
            val=True,
        )
        best_weights = Path(results.save_dir) / "weights" / "best.pt"
        LOGGER.info("Training complete. Best weights at %s", best_weights)
        return best_weights
