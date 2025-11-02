# System Architecture

## High-Level Flow
1. **Acquisition**: Google Earth Engine exports Sentinel-2 imagery for the configured area and dates.
2. **Preprocessing**: Imagery is downloaded, radiometrically corrected, tiled, and optionally segmented.
3. **Detection**: YOLOv8 model infers potential constructions on processed tiles.
4. **Verification**: Detected polygons are projected, dissolved, and compared against cadastral boundaries.
5. **Alerting**: Detections outside approved parcels are persisted as GeoJSON and text summaries.
6. **Visualization**: Streamlit dashboard renders detections on an interactive Folium map with filters and metrics.

## Component Diagram
- `scripts/download_imagery.py` invokes `src.data.gee` to export and retrieve imagery.
- `scripts/preprocess_imagery.py` calls `src.data.tiling` utilities.
- `scripts/train_detector.py` orchestrates fine-tuning through `src.detection.trainer`.
- `scripts/run_inference.py` uses `src.detection.inference` to generate bounding boxes and shapely polygons.
- `scripts/verify_detections.py` leverages `src.geospatial.verification` to cross-check cadastral layers.
- `src.visualization.dashboard` reads detections, metrics, and map tokens to power the UI.

## Data Contracts
- Imagery tiles: `.png` plus `.json` metadata with georeferencing offsets.
- YOLO annotations: `labels/<tile>.txt` containing class and normalized bounding boxes.
- Verified detections: GeoJSON FeatureCollection with `status`, `parcel_id`, `confidence`, `area_sqm`.
- Reports: Markdown summaries with embedded figures referenced from `reports/figures`.

## Non-Functional Concerns
- **Reproducibility**: All configuration in YAML; environment pinned in `requirements.txt`.
- **Traceability**: Logging per step using `src.utils.logging.configure_logging`.
- **Extensibility**: Modular pipeline components with dataclasses for configuration.
- **Performance**: Tile size configurable; GPU use delegated to Ultralytics if available.
- **Security**: Secrets isolated under `secrets/` and loaded via `.env` or settings YAML.
