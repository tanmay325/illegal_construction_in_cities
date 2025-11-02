"""Unit tests for geoutils helpers."""

from __future__ import annotations

import geopandas as gpd

from src.utils.geoutils import AffineTransform, bbox_to_polygon, polygons_from_detections


def test_bbox_to_polygon_creates_expected_coordinates():
    bbox = (10.0, 20.0, 12.0, 22.0)
    polygon = bbox_to_polygon(bbox)
    assert polygon.bounds == bbox


def test_polygons_from_detections_creates_geodataframe(tmp_path):
    transform = AffineTransform(x_origin=0.0, y_origin=0.0, x_pixel_size=0.1, y_pixel_size=-0.1)
    detections = [((0, 0, 10, 10), 0.9, "building")]
    gdf = polygons_from_detections(detections, transform)
    assert isinstance(gdf, gpd.GeoDataFrame)
    assert len(gdf) == 1
    assert gdf.iloc[0]["confidence"] == 0.9
