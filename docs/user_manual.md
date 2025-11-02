# User Manual

## Prerequisites
- Windows 10/11 with Python 3.10+
- Google Earth Engine credentials or service account
- GIS layers stored in `data/cadastral`
- Annotated training data (optional, required for fine-tuning)

## Environment Setup
1. Create and activate the virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Copy `config/settings.example.yaml` to `config/settings.yaml` and populate credentials.
3. If using `.env`, place it at the project root with additional secrets.

## Running the Pipeline
1. **Download Imagery**
   ```powershell
   python scripts\download_imagery.py --config config\project.yaml
   ```
2. **Preprocess**
   ```powershell
   python scripts\preprocess_imagery.py --config config\project.yaml
   ```
3. **Train Detector (Optional)**
   ```powershell
   python scripts\train_detector.py --config config\project.yaml
   ```
4. **Run Inference**
   ```powershell
   python scripts\run_inference.py --config config\project.yaml --weights models\best.pt
   ```
5. **Verify Against Cadastral Maps**
   ```powershell
   python scripts\verify_detections.py --config config\project.yaml
   ```
6. **Generate Report**
   ```powershell
   python scripts\generate_report.py --config config\project.yaml
   ```

## Dashboard
Launch the monitoring dashboard after detections are generated:
```powershell
streamlit run src\visualization\dashboard.py -- --config config\project.yaml
```

## Troubleshooting
- **Earth Engine Errors**: Ensure `earthengine authenticate` has been executed for the active account.
- **Missing GeoPandas Dependencies**: Install OSGeo4W (Windows) or use `conda` to satisfy GDAL.
- **Empty Detection Results**: Lower `inference.confidence_threshold` in `config/project.yaml` and re-run inference.
- **Dashboard Map Not Loading**: Verify internet connectivity and Mapbox/Leaflet token in `config/settings.yaml`.

## Support
Document questions in `reports/evaluation.md`; include command logs, stack traces, and dataset references.
