
from pathlib import Path
from typing import Any

from deepface import DeepFace
from deepface.modules.exceptions import FaceNotDetected


class FaceDetectionService:
    MODEL_NAME = "retinaface"
    MODEL_VERSION = "0.0.19"

    def detect_faces(self, image_path: str | Path) -> list[dict[str, Any]]:
        image_path = Path(image_path)

        if not image_path.is_file():
            raise FileNotFoundError(f"Image not found: {image_path}")

        try:
            results = DeepFace.extract_faces(
                img_path=str(image_path),
                detector_backend=self.MODEL_NAME,
                enforce_detection=True,
                align=True,
                anti_spoofing=False,
            )
        except FaceNotDetected:
            return []

        detections = []

        for result in results:
            facial_area = result.get("facial_area", {})

            width = facial_area.get("w", 0)
            height = facial_area.get("h", 0)
            confidence = result.get("confidence", 0)

            if width <= 0 or height <= 0:
                continue

            detections.append({
                "bounding_box": {
                    "x": max(0, facial_area.get("x", 0)),
                    "y": max(0, facial_area.get("y", 0)),
                    "width": width,
                    "height": height,
                },
                "confidence": confidence,
                "model_name": self.MODEL_NAME,
                "model_version": self.MODEL_VERSION,
            })

        return detections
