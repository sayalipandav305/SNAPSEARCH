from pathlib import Path

import cv2
from deepface import DeepFace


class FaceEmbeddingService:
    MODEL_NAME = "Facenet512"
    MODEL_VERSION = "1"

    def generate_embedding(
        self,
        image_path: str | Path,
        bounding_box: dict,
    ) -> list[float]:
        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError("Could not read image.")

        x = int(bounding_box["x"])
        y = int(bounding_box["y"])
        width = int(bounding_box["width"])
        height = int(bounding_box["height"])

        image_height, image_width = image.shape[:2]

        x1 = max(0, x)
        y1 = max(0, y)
        x2 = min(image_width, x + width)
        y2 = min(image_height, y + height)

        face_crop = image[y1:y2, x1:x2]

        if face_crop.size == 0:
            raise ValueError("Invalid face crop.")

        results = DeepFace.represent(
            img_path=face_crop,
            model_name=self.MODEL_NAME,
            detector_backend="skip",
            enforce_detection=False,
            align=False,
            normalization="Facenet2018",
        )

        if not results:
            raise ValueError("Face embedding generation failed.")

        embedding = results[0]["embedding"]

        if len(embedding) != 512:
            raise ValueError("Expected 512-dimensional embedding.")

        return [float(value) for value in embedding]