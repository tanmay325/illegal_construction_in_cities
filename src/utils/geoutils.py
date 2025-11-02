"""Helper functions for geospatial conversions and validations."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Tuple

import geopandas as gpd
from pyproj import Transformer
from shapely.geometry import Polygon
from shapely.ops import transform as shapely_transform


@dataclass(slots=True)
class AffineTransform:
    """Minimal affine transform description for raster georeferencing."""

    x_origin: float
    y_origin: float
    x_pixel_size: float
    y_pixel_size: float

    def pixel_to_coords(self, x_min: float, y_min: float, x_max: float, y_max: float) -> Tuple[float, float, float, float]:
        lon_min = self.x_origin + x_min * self.x_pixel_size
        lon_max = self.x_origin + x_max * self.x_pixel_size
        lat_max = self.y_origin + y_min * self.y_pixel_size
        lat_min = self.y_origin + y_max * self.y_pixel_size
        return lon_min, lat_min, lon_max, lat_max


def load_vector_layer(path: str | Path) -> gpd.GeoDataFrame:
    """Load a vector layer into a GeoDataFrame with WGS84 projection."""

    gdf = gpd.read_file(Path(path))
    if gdf.crs is None:
        raise ValueError(f"Vector layer {path} lacks CRS information")
    return gdf.to_crs("EPSG:4326")


def bbox_to_polygon(coords: Tuple[float, float, float, float]) -> Polygon:
    """Convert bbox (min_lon, min_lat, max_lon, max_lat) to a shapely Polygon."""

    lon_min, lat_min, lon_max, lat_max = coords
    return Polygon([(lon_min, lat_min), (lon_max, lat_min), (lon_max, lat_max), (lon_min, lat_max)])
def reproject_geometry(geometry, source_epsg: int, target_epsg: int = 4326):
    """Reproject a shapely geometry between EPSG codes."""

    transformer = Transformer.from_crs(source_epsg, target_epsg, always_xy=True)
    return shapely_transform(transformer.transform, geometry)


def dissolve_overlaps(gdf: gpd.GeoDataFrame, group_field: str) -> gpd.GeoDataFrame:
    """Dissolve polygons by a grouping field to avoid duplicate parcel boundaries."""

    return gdf.dissolve(by=group_field).reset_index()


def filter_geometries_within(gdf: gpd.GeoDataFrame, mask: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Return subset of geometries that intersect mask."""

    return gpd.overlay(gdf, mask, how="intersection")


def polygons_from_detections(
    detections: Iterable[Tuple[Tuple[float, float, float, float], float, str]],
    transform: AffineTransform,
) -> gpd.GeoDataFrame:
    """Create GeoDataFrame from detection results with geospatial context."""

    records = []
    for bbox, confidence, label in detections:
        lon_min, lat_min, lon_max, lat_max = transform.pixel_to_coords(*bbox)
        geometry = bbox_to_polygon((lon_min, lat_min, lon_max, lat_max))
        records.append({
            "confidence": confidence,
            "label": label,
            "geometry": geometry,
        })
    return gpd.GeoDataFrame(records, crs="EPSG:4326")
