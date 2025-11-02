"""Utilities for handling YOLO annotation files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List


@dataclass(slots=True)
class YoloBox:
    class_id: int
    x_center: float
    y_center: float
    width: float
    height: float

    def to_pixel_bbox(self, image_width: int, image_height: int) -> tuple[int, int, int, int]:
        x_min = int((self.x_center - self.width / 2) * image_width)
        y_min = int((self.y_center - self.height / 2) * image_height)
        x_max = int((self.x_center + self.width / 2) * image_width)
        y_max = int((self.y_center + self.height / 2) * image_height)
        return x_min, y_min, x_max, y_max


def read_yolo_file(path: Path) -> List[YoloBox]:
    if not path.exists():
        return []
    boxes: List[YoloBox] = []
    for line in path.read_text(encoding="utf-8").strip().splitlines():
        parts = [float(p) for p in line.split()]
        boxes.append(YoloBox(int(parts[0]), *parts[1:]))
    return boxes


def write_yolo_file(path: Path, boxes: Iterable[YoloBox]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"{box.class_id} {box.x_center:.6f} {box.y_center:.6f} {box.width:.6f} {box.height:.6f}" for box in boxes]
    path.write_text("\n".join(lines), encoding="utf-8")
