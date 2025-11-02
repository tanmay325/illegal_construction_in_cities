"""Utilities for loading and validating project configuration."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Mapping, MutableMapping

import yaml


@dataclass(slots=True)
class PathsConfig:
    """Path configuration with project-root aware resolution."""

    raw_imagery: Path
    interim_imagery: Path
    processed_tiles: Path
    cadastral_layers: Path
    detections: Path
    models: Path
    reports: Path


@dataclass(slots=True)
class ImageryConfig:
    provider: str
    collection: str
    area_of_interest: Path
    start_date: str
    end_date: str
    max_cloud_cover: int
    export_scale: int
    export_crs: str


@dataclass(slots=True)
class PreprocessingConfig:
    tile_size: int
    tile_overlap: float
    histogram_equalization: bool
    denoise_method: str
    denoise_params: Dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class TrainingConfig:
    model_name: str
    epochs: int
    batch: int
    img_size: int
    augment: bool
    patience: int
    val_split: float
    pretrained: bool
    data_yaml: Path


@dataclass(slots=True)
class InferenceConfig:
    confidence_threshold: float
    iou_threshold: float
    max_detections: int
    save_visualizations: bool


@dataclass(slots=True)
class VerificationConfig:
    buffer_meters: float
    parcel_id_field: str
    accepted_classes: list[str]


@dataclass(slots=True)
class AlertsConfig:
    priority_threshold: float
    email_enabled: bool
    sms_enabled: bool
    recipients: list[str]


@dataclass(slots=True)
class ReportingConfig:
    include_confusion_matrix: bool
    include_precision_recall: bool
    include_case_studies: bool


@dataclass(slots=True)
class ProjectConfig:
    root_dir: Path
    raw: Dict[str, Any]
    paths: PathsConfig
    imagery: ImageryConfig
    preprocessing: PreprocessingConfig
    training: TrainingConfig
    inference: InferenceConfig
    verification: VerificationConfig
    alerts: AlertsConfig
    reporting: ReportingConfig


def _load_yaml(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, MutableMapping):
        raise ValueError(f"Configuration at {path} must be a mapping")
    return dict(data)


def _resolve_path(base: Path, maybe_path: str | Path) -> Path:
    possible = Path(maybe_path)
    return possible if possible.is_absolute() else (base / possible).resolve()


def _resolve_paths_section(base: Path, section: Mapping[str, Any]) -> Dict[str, Path]:
    resolved: Dict[str, Path] = {}
    for key, value in section.items():
        resolved[key] = _resolve_path(base, value)
    return resolved


def load_project_config(path: str | Path) -> ProjectConfig:
    config_path = Path(path).resolve()
    project_root = config_path.parent.parent
    raw_config = _load_yaml(config_path)

    paths_section = raw_config.get("paths", {})
    imagery_section = raw_config.get("imagery", {})
    preprocessing_section = raw_config.get("preprocessing", {})
    training_section = raw_config.get("training", {})
    inference_section = raw_config.get("inference", {})
    verification_section = raw_config.get("verification", {})
    alerts_section = raw_config.get("alerts", {})
    reporting_section = raw_config.get("reporting", {})

    paths = PathsConfig(**_resolve_paths_section(project_root, paths_section))
    imagery = ImageryConfig(
        area_of_interest=_resolve_path(project_root, imagery_section["area_of_interest"]),
        **{k: v for k, v in imagery_section.items() if k != "area_of_interest"},
    )
    training = TrainingConfig(
        data_yaml=_resolve_path(project_root, training_section["data_yaml"]),
        **{k: v for k, v in training_section.items() if k != "data_yaml"},
    )

    preprocessing = PreprocessingConfig(**preprocessing_section)
    inference = InferenceConfig(**inference_section)
    verification = VerificationConfig(**verification_section)
    alerts = AlertsConfig(**alerts_section)
    reporting = ReportingConfig(**reporting_section)

    return ProjectConfig(
        root_dir=project_root,
        raw=raw_config,
        paths=paths,
        imagery=imagery,
        preprocessing=preprocessing,
        training=training,
        inference=inference,
        verification=verification,
        alerts=alerts,
        reporting=reporting,
    )


def load_settings(path: str | Path | None) -> Dict[str, Any]:
    if path is None:
        return {}
    settings_path = Path(path)
    if not settings_path.exists():
        raise FileNotFoundError(f"Settings file not found: {settings_path}")
    return _load_yaml(settings_path)
