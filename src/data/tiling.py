"""Imagery preprocessing and tiling helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Iterator, Tuple

import cv2
import numpy as np


def load_image(path: Path) -> np.ndarray:
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(f"Unable to read image: {path}")
    return image


def enhance_contrast(image: np.ndarray, use_histogram_eq: bool = True) -> np.ndarray:
    if not use_histogram_eq:
        return image
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l_eq = cv2.equalizeHist(l)
    lab_eq = cv2.merge((l_eq, a, b))
    return cv2.cvtColor(lab_eq, cv2.COLOR_LAB2BGR)


def denoise_image(image: np.ndarray, method: str = "bilateral", **params) -> np.ndarray:
    if method == "bilateral":
        return cv2.bilateralFilter(image, params.get("d", 9), params.get("sigmaColor", 75), params.get("sigmaSpace", 75))
    if method == "median":
        return cv2.medianBlur(image, params.get("ksize", 5))
    if method == "gaussian":
        return cv2.GaussianBlur(image, (params.get("ksize", 5), params.get("ksize", 5)), params.get("sigmaX", 0))
    return image


def sliding_window_tiles(image: np.ndarray, tile_size: int, overlap: float) -> Iterator[Tuple[np.ndarray, Tuple[int, int]]]:
    step = int(tile_size * (1 - overlap))
    height, width = image.shape[:2]
    for y in range(0, height - tile_size + 1, step):
        for x in range(0, width - tile_size + 1, step):
            yield image[y : y + tile_size, x : x + tile_size], (x, y)


def save_tile(tile: np.ndarray, output_dir: Path, tile_name: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    tile_path = output_dir / tile_name
    cv2.imwrite(str(tile_path), tile)
    return tile_path


def preprocess_and_tile(
    image_path: Path,
    output_dir: Path,
    tile_size: int,
    overlap: float,
    histogram_equalization: bool,
    denoise_method: str,
    denoise_params: dict,
) -> Iterable[Tuple[Path, Tuple[int, int]]]:
    image = load_image(image_path)
    image = enhance_contrast(image, histogram_equalization)
    image = denoise_image(image, denoise_method, **denoise_params)

    for idx, (tile, (x, y)) in enumerate(sliding_window_tiles(image, tile_size, overlap)):
        tile_name = f"{image_path.stem}_x{x}_y{y}_{idx}.png"
        saved_path = save_tile(tile, output_dir, tile_name)
        yield saved_path, (x, y)
