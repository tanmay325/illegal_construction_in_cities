"""High-level orchestration for the detection pipeline."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, Iterable, Optional

import geopandas as gpd

from src.data.gee import GEEClient, GEEConfig
from src.data.tiling import preprocess_and_tile
from src.detection.inference import DetectionResult, InferenceJobConfig, YoloDetector
from src.detection.trainer import TrainingJobConfig, YoloTrainer
from src.geospatial.verification import VerificationJobConfig, load_cadastral_layer, verify_detections
from src.utils.config_loader import ProjectConfig
from src.utils.geoutils import AffineTransform, polygons_from_detections

LOGGER = logging.getLogger(__name__)


class PipelineOrchestrator:
    def __init__(self, config: ProjectConfig, settings: Optional[Dict[str, str]] = None):
        self.config = config
        self.settings = settings or {}

    # Acquisition -----------------------------------------------------------------
    def download_imagery(self, destination_folder: str = "GEE_Exports") -> None:
        gee_settings = self.settings.get("earth_engine", {})
        client = GEEClient(
            GEEConfig(
                collection=self.config.imagery.collection,
                area_of_interest=self.config.imagery.area_of_interest,
                start_date=self.config.imagery.start_date,
                end_date=self.config.imagery.end_date,
                max_cloud_cover=self.config.imagery.max_cloud_cover,
                export_scale=self.config.imagery.export_scale,
                export_crs=self.config.imagery.export_crs,
            )
        )
        GEEClient.initialize(
            service_account=gee_settings.get("service_account"),
            private_key_path=Path(gee_settings["private_key_path"])) if gee_settings.get("private_key_path") else GEEClient.initialize()
        task = client.export_image(destination=destination_folder, description="illegal_construction_export")
        GEEClient.wait_for_task(task)

    # Preprocessing ---------------------------------------------------------------
    def preprocess_imagery(self) -> Iterable[Path]:
        tiles_output = self.config.paths.processed_tiles
        tiles_output.mkdir(parents=True, exist_ok=True)
        generated_tiles: list[Path] = []
        for image_path in Path(self.config.paths.raw_imagery).glob("*.png"):
            for tile_path, _ in preprocess_and_tile(
                image_path=image_path,
                output_dir=tiles_output,
                tile_size=self.config.preprocessing.tile_size,
                overlap=self.config.preprocessing.tile_overlap,
                histogram_equalization=self.config.preprocessing.histogram_equalization,
                denoise_method=self.config.preprocessing.denoise_method,
                denoise_params=self.config.preprocessing.denoise_params,
            ):
                generated_tiles.append(tile_path)
        LOGGER.info("Generated %d tiles", len(generated_tiles))
        return generated_tiles

    # Training --------------------------------------------------------------------
    def train_detector(self, resume_checkpoint: Optional[Path] = None) -> Path:
        trainer = YoloTrainer(
            TrainingJobConfig(
                model_name=self.config.training.model_name,
                data_yaml=self.config.training.data_yaml,
                epochs=self.config.training.epochs,
                batch=self.config.training.batch,
                img_size=self.config.training.img_size,
                augment=self.config.training.augment,
                patience=self.config.training.patience,
                val_split=self.config.training.val_split,
                pretrained=self.config.training.pretrained,
                project_dir=self.config.paths.models,
            )
        )
        return trainer.train(resume_checkpoint)

    # Inference -------------------------------------------------------------------
    def run_inference(self, weights: Path, tiles: Optional[Iterable[Path]] = None) -> Dict[Path, Iterable[DetectionResult]]:
        detector = YoloDetector(
            InferenceJobConfig(
                weights=weights,
                confidence_threshold=self.config.inference.confidence_threshold,
                iou_threshold=self.config.inference.iou_threshold,
                max_detections=self.config.inference.max_detections,
            )
        )
        tile_paths = list(tiles or Path(self.config.paths.processed_tiles).glob("*.png"))
        LOGGER.info("Running inference on %d tiles", len(tile_paths))
        return detector.batch_predict(tile_paths)

    # Verification ----------------------------------------------------------------
    def verify(self, detections: Dict[Path, Iterable[DetectionResult]], transform: AffineTransform) -> gpd.GeoDataFrame:
        detection_records = []
        for path, results in detections.items():
            for result in results:
                bbox = result.bbox
                detection_records.append((bbox, result.confidence, result.class_name))
        detections_gdf = polygons_from_detections(detection_records, transform)

        cadastral_path = Path(self.config.paths.cadastral_layers)
        cadastral_files = list(cadastral_path.glob("*.geojson"))
        if not cadastral_files:
            raise FileNotFoundError("No cadastral layers found in data/cadastral")
        cadastral = load_cadastral_layer(
            VerificationJobConfig(
                cadastral_path=cadastral_files[0],
                parcel_id_field=self.config.verification.parcel_id_field,
                buffer_meters=self.config.verification.buffer_meters,
            )
        )
        verified = verify_detections(
            detections=detections_gdf,
            cadastral=cadastral,
            config=VerificationJobConfig(
                cadastral_path=cadastral_files[0],
                parcel_id_field=self.config.verification.parcel_id_field,
                buffer_meters=self.config.verification.buffer_meters,
            ),
        )
        output_path = Path(self.config.paths.detections) / "verified_detections.geojson"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        verified.to_file(output_path, driver="GeoJSON")
        LOGGER.info("Wrote verified detections to %s", output_path)
        return verified

    # Utility ---------------------------------------------------------------------
    def export_alerts_json(self, verified: gpd.GeoDataFrame) -> Path:
        alerts = []
        for _, row in verified.iterrows():
            centroid = row.geometry.centroid
            alerts.append(
                {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [centroid.x, centroid.y],
                    },
                    "properties": {
                        "status": row.get("status", "unknown"),
                        "confidence": float(row.get("confidence", 0.0)),
                        "parcel_id": row.get(self.config.verification.parcel_id_field, "N/A"),
                    },
                }
            )
        feature_collection = {"type": "FeatureCollection", "features": alerts}
        output_path = Path(self.config.paths.detections) / "alerts.geojson"
        output_path.write_text(json.dumps(feature_collection, indent=2), encoding="utf-8")
        LOGGER.info("Exported alerts GeoJSON to %s", output_path)
        return output_path
