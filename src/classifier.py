"""
Модуль классификации зёрен по визуальным признакам.

На этапе MVP класс используется для постобработки меток от детектора.
В будущем здесь можно разместить отдельную CNN-классификацию вырезанных ROI.
"""

import cv2
import numpy as np

from config import CLASS_NAMES, THRESHOLD


class GrainClassifier:
    """
    Уточняет или переопределяет классификацию зерна на основе признаков ROI.
    """

    def __init__(self, confidence_threshold: float = THRESHOLD) -> None:
        """
        :param confidence_threshold: Минимальная уверенность для принятия метки.
        """
        self.confidence_threshold = confidence_threshold
        self.class_names = CLASS_NAMES

    def classify(self, image: np.ndarray, detection: dict) -> dict:
        """
        Принимает исходное изображение и словарь детекции, возвращает
        обновлённый словарь с уточнённой меткой.

        :param image:     Полное BGR-изображение.
        :param detection: Словарь детекции от GrainDetector (bbox, conf, label...).
        :return:          Обновлённый словарь детекции.
        """
        # Вырезаем область интереса (ROI) по координатам bounding box
        roi = self._extract_roi(image, detection["bbox"])

        # Если уверенность детектора выше порога — оставляем метку как есть
        if detection["conf"] >= self.confidence_threshold:
            return detection

        # Иначе пробуем уточнить класс по признакам цвета/текстуры
        refined_label = self._rule_based_classify(roi)
        detection = detection.copy()
        detection["label"] = refined_label
        return detection

    def classify_batch(self, image: np.ndarray, detections: list[dict]) -> list[dict]:
        """
        Классифицирует все детекции на изображении пакетно.

        :param image:      Полное BGR-изображение.
        :param detections: Список детекций от GrainDetector.
        :return:           Список детекций с уточнёнными метками.
        """
        return [self.classify(image, det) for det in detections]

    def _extract_roi(self, image: np.ndarray, bbox: list[int]) -> np.ndarray:
        """
        Вырезает прямоугольную область из изображения по координатам bbox.

        :param image: Полное изображение.
        :param bbox:  [x1, y1, x2, y2].
        :return:      Вырезанная область.
        """
        x1, y1, x2, y2 = bbox
        # Обрезаем координаты, чтобы не выйти за границы изображения
        h, w = image.shape[:2]
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)
        return image[y1:y2, x1:x2]

    def _rule_based_classify(self, roi: np.ndarray) -> str:
        """
        Простая эвристическая классификация по цветовым характеристикам ROI.

        Логика (MVP):
          - тёмные пятна → damaged
          - зеленоватый оттенок → sprouted
          - нестандартная форма/цвет → foreign
          - иначе → healthy

        :param roi: Вырезанная область зерна (BGR).
        :return:    Название класса.
        """
        if roi.size == 0:
            return "healthy"

        # Переводим в HSV для анализа цвета
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mean_hue = float(np.mean(hsv[:, :, 0]))
        mean_val = float(np.mean(hsv[:, :, 2]))

        # Зеленоватый оттенок (Hue ≈ 35–85) → проросшее
        if 35 <= mean_hue <= 85:
            return "sprouted"

        # Очень тёмный пиксель → повреждённое
        if mean_val < 80:
            return "damaged"

        # Нестандартный оттенок → примесь
        if mean_hue < 10 or mean_hue > 160:
            return "foreign"

        return "healthy"