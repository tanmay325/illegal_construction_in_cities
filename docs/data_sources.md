# Data Sources & Acquisition

## Satellite Imagery
- **Provider**: Google Earth Engine Sentinel-2 Level-2A (`COPERNICUS/S2_SR`).
- **Resolution**: 10 m bands (B2, B3, B4, B8).
- **Acquisition Steps**:
  1. Sign up for Google Earth Engine with institutional email.
  2. Authenticate locally via `earthengine authenticate` or service account JSON.
  3. Use the supplied `scripts/download_imagery.py` to trigger exports and download results.
- **Alternatives**: Planet NICFI (4.7 m monthly composites), Maxar Open Data (post-disaster), or local GIS departments.

## Cadastral Maps
- **Primary**: State e-governance portals (e.g., `https://bhunaksha.nic.in/`).
- **Formats**: Shapefile (`.shp`), GeoPackage (`.gpkg`), or GeoJSON.
- **Required Fields**: Unique parcel identifier, land-use code (if available), area.
- **Download Guidance**: Use GIS portal export tools; convert to WGS84 (`EPSG:4326`) using QGIS or `ogr2ogr`.

## Ground Truth / Training Labels
- **Source**: Manually annotated imagery or publicly available building footprints (e.g., Microsoft Building Footprints).
- **Annotation Tooling**: Label Studio, RoboFlow, or CVAT; export to YOLO format.
- **Recommended Classes**:
  - `0`: New/unauthorized structure
  - `1`: Authorized building (optional for contrastive training)

## Auxiliary Layers
- **Road Networks**: OpenStreetMap extracts via `osmnx` for context.
- **Zoning Maps**: Municipal planning documents to enrich alert metadata.

## Data Governance
- Respect licensing terms of imagery and cadastral data.
- Maintain an ingestion log in `reports/evaluation.md` covering dates, sources, and known limitations.
