# AI-Based Detection of Illegal Construction in Cities

## Project Overview
This project build detects potentially unauthorized constructions by analyzing satellite imagery, matching detections against official cadastral layers, and surfacing actionable alerts through an interactive dashboard. The workflow is designed for a final-year engineering project and focuses on a clear, reproducible pipeline rather than enterprise deployment.

## Key Features
- Automated ingestion of Sentinel imagery through Google Earth Engine (GEE) APIs.
- Image preprocessing (tiling, enhancement, segmentation) to prepare data for detection.
- YOLOv8 fine-tuning pipeline tailored for aerial/satellite imagery.
- Geospatial comparison between detections and cadastral parcels using GeoPandas.
- GeoJSON alert generation with centroid coordinates and metadata.
- Streamlit-based monitoring dashboard with Folium maps and alert filters.
- Optional email/SMS alert hooks with templated notification payloads.

## Repository Layout
```
Final_Year_Project/
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── config/
│   ├── __init__.py
│   ├── project.yaml
│   └── settings.example.yaml
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   ├── cadastral/
│   └── detections/
├── docs/
│   ├── architecture.md
│   ├── data_sources.md
│   └── user_manual.md
├── models/
│   └── README.md
├── notebooks/
│   └── 01_exploration.ipynb
├── reports/
│   ├── figures/
│   └── evaluation.md
├── scripts/
│   ├── download_imagery.py
│   ├── preprocess_imagery.py
│   ├── train_detector.py
│   ├── run_inference.py
│   ├── verify_detections.py
│   └── generate_report.py
├── src/
│   ├── __init__.py
│   ├── pipeline.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── gee.py
│   │   ├── tiling.py
│   │   └── annotations.py
│   ├── detection/
│   │   ├── __init__.py
│   │   ├── trainer.py
│   │   └── inference.py
│   ├── geospatial/
│   │   ├── __init__.py
│   │   └── verification.py
│   ├── pipeline_components/
│   │   ├── __init__.py
│   │   └── orchestrator.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── config_loader.py
│   │   ├── geoutils.py
│   │   └── logging.py
│   └── visualization/
│       ├── __init__.py
│       └── dashboard.py
└── tests/
    ├── __init__.py
    ├── test_geoutils.py
    └── test_pipeline.py
```

## Quick Start
1. **Create environment**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. **Authenticate to Earth Engine**
   ```powershell
   earthengine authenticate
   ```
3. **Download imagery**
   ```powershell
   python scripts\download_imagery.py --area configs\study_area.geojson --start 2024-01-01 --end 2024-01-31
   ```
4. **Preprocess & tile**
   ```powershell
   python scripts\preprocess_imagery.py
   ```
5. **Train detector** (after annotating samples)
   ```powershell
   python scripts\train_detector.py --config config\project.yaml
   ```
6. **Run inference & verification**
   ```powershell
   python scripts\run_inference.py
   python scripts\verify_detections.py
   ```
7. **Launch dashboard**
   ```powershell
   streamlit run src\visualization\dashboard.py
   ```

## Data Requirements
- Sentinel-2 or equivalent multispectral imagery exported via GEE.
- Annotated training tiles for new/illegal constructions (
  YOLO format preferred).
- Official cadastral boundaries as GeoJSON, Shapefile, or CSV with polygon WKT.

## Documentation Index
- `docs/architecture.md`: System design, modules, and data flow.
- `docs/data_sources.md`: Acquisition instructions and metadata schema.
- `docs/user_manual.md`: How to operate scripts and dashboard.
- `reports/evaluation.md`: Add results, metrics, and case studies.

## Contributing
- Use semantic commit messages.
- Ensure `pytest` passes before pushing.
- Update documentation for any pipeline changes.

## License
Specify licensing terms here (e.g., MIT, Apache 2.0) once confirmed with project supervisor.
