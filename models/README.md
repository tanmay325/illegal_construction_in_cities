# Model Artifacts

Store trained YOLO weights and exported ONNX/TorchScript models here. Suggested naming conventions:

- `yolov8n-illegal-detector.pt`: Fine-tuned PyTorch weights
- `yolov8n-illegal-detector.onnx`: Exported ONNX for deployment
- `train_metrics.json`: Ultralytics training metrics snapshot
- `confusion_matrix.png`: Evaluation figure referenced by reports

Keep large artifacts out of source control by leveraging Git LFS or external storage.
