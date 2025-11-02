"""Smoke tests for pipeline configuration."""

from __future__ import annotations

from pathlib import Path

from src.utils.config_loader import load_project_config


def test_config_loader_resolves_paths():
    config = load_project_config("config/project.yaml")
    assert config.paths.raw_imagery.is_absolute()
    assert config.paths.detections.is_absolute()
