"""
Модуль детекции зёрен на изображении с помощью YOLOv8.
"""

from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

from config import MODEL_PATH, THRESHOLD, IOU_THRESHOLD, CLASS_NAMES


class GrainDetector:
    """Обнаруживает отдельные зёрна на фотографии с помощью YOLOv8."""

    def __init__(self, model_path: Path = MODEL_PATH) -> None:
        """
        Загружает модель YOLOv8 из файла весов.

        :param model_path: Путь к файлу best.pt с обученными весами.
        """
        # Загружаем модель; если файл отсутствует, ultralytics выбросит ошибку
        self.model = YOLO(str(model_path))
        self.class_names = CLASS_NAMES

    def detect(
        self,
        image: np.ndarray,
        confidence: float = THRESHOLD,
        iou: float = IOU_THRESHOLD,
    ) -> list[dict]:
        """
        Запускает инференс модели на переданном изображении.

        Возвращает список словарей с полями:
          - bbox   : [x1, y1, x2, y2] — координаты рамки в пикселях
          - conf   : float — уверенность модели
          - class_id : int — индекс класса
          - label  : str  — название класса

        :param image:      BGR-изображение (numpy array).
        :param confidence: Минимальный порог уверенности.
        :param iou:        Порог IoU для NMS.
        :return:           Список обнаруженных объектов.
        """
        # Передаём изображение в модель и получаем сырые результаты
        results = self.model.predict(
            source=image,
            conf=confidence,
            iou=iou,
            verbose=False,
        )
        return self._parse_results(results)

    def detect_from_file(self, image_path: str | Path) -> list[dict]:
        """
        Читает изображение с диска и выполняет детекцию.

        :param image_path: Путь к файлу изображения.
        :return:           Список обнаруженных объектов.
        """
        # Загружаем изображение через OpenCV (BGR)
        image = cv2.imread(str(image_path))
        if image is None:
            raise FileNotFoundError(f"Не удалось открыть изображение: {image_path}")
        return self.detect(image)

    def _parse_results(self, results) -> list[dict]:
        """
        Преобразует сырой вывод YOLO в удобный список словарей.

        :param results: Объект Results из ultralytics.
        :return:        Список детекций в стандартном формате.
        """
        detections: list[dict] = []

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                class_id = int(box.cls[0])
                label = (
                    self.class_names[class_id]
                    if class_id < len(self.class_names)
                    else "unknown"
                )
                detections.append(
                    {
                        "bbox": [int(x1), int(y1), int(x2), int(y2)],
                        "conf": round(conf, 4),
                        "class_id": class_id,
                        "label": label,
                    }
                )

        return detections