"""
Модуль визуализации: отрисовка bounding box-ов и легенды на изображении.
"""

from pathlib import Path

import cv2
import numpy as np

from config import (
    CLASS_COLORS,
    CLASS_NAMES,
    BOX_THICKNESS,
    FONT_SCALE,
    FONT_THICKNESS,
)
from src.analyzer import GrainReport


class GrainVisualizer:
    """Рисует bounding box-ы и статистику на изображении."""

    def __init__(self) -> None:
        self.colors = CLASS_COLORS
        self.font = cv2.FONT_HERSHEY_SIMPLEX

    def draw(self, image: np.ndarray, report: GrainReport) -> np.ndarray:
        """
        Рисует рамки вокруг каждого зерна и подпись с классом/уверенностью.

        :param image:  Оригинальное BGR-изображение.
        :param report: Результат GrainAnalyzer.analyze() с детекциями.
        :return:       Аннотированная копия изображения.
        """
        # Работаем с копией, чтобы не изменять оригинал
        annotated = image.copy()

        for det in report.detections:
            x1, y1, x2, y2 = det["bbox"]
            label = det["label"]
            conf = det["conf"]
            color = self.colors.get(label, (200, 200, 200))

            # Рисуем прямоугольник вокруг зерна
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, BOX_THICKNESS)

            # Формируем текст подписи: класс + уверенность
            text = f"{label} {conf:.2f}"
            (tw, th), baseline = cv2.getTextSize(
                text, self.font, FONT_SCALE, FONT_THICKNESS
            )

            # Закрашенный фон под текстом для читаемости
            cv2.rectangle(
                annotated,
                (x1, y1 - th - baseline - 4),
                (x1 + tw + 2, y1),
                color,
                cv2.FILLED,
            )
            cv2.putText(
                annotated,
                text,
                (x1 + 1, y1 - baseline - 2),
                self.font,
                FONT_SCALE,
                (255, 255, 255),
                FONT_THICKNESS,
                cv2.LINE_AA,
            )

        # Добавляем легенду с итоговой статистикой
        annotated = self._draw_legend(annotated, report)
        return annotated

    def save(self, image: np.ndarray, output_path: str | Path) -> None:
        """
        Сохраняет аннотированное изображение на диск.

        :param image:       Аннотированное BGR-изображение.
        :param output_path: Путь к выходному файлу.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_path), image)

    def _draw_legend(self, image: np.ndarray, report: GrainReport) -> np.ndarray:
        """
        Рисует прямоугольную легенду в правом верхнем углу изображения
        с количеством и процентом зёрен каждого класса.

        :param image:  Изображение с уже нанесёнными рамками.
        :param report: Отчёт со статистикой.
        :return:       Изображение с легендой.
        """
        ru_names = {
            "healthy":  "Здоровые",
            "damaged":  "Повреждённые",
            "sprouted": "Проросшие",
            "foreign":  "Примеси",
        }

        line_height = 26
        padding = 10
        legend_w = 230
        legend_h = (len(CLASS_NAMES) + 2) * line_height + padding * 2

        h, w = image.shape[:2]
        x0 = w - legend_w - 10
        y0 = 10

        # Полупрозрачный фон легенды
        overlay = image.copy()
        cv2.rectangle(
            overlay,
            (x0, y0),
            (x0 + legend_w, y0 + legend_h),
            (30, 30, 30),
            cv2.FILLED,
        )
        cv2.addWeighted(overlay, 0.65, image, 0.35, 0, image)

        # Заголовок
        cv2.putText(
            image,
            f"Всего: {report.total_grains}",
            (x0 + padding, y0 + padding + line_height),
            self.font,
            FONT_SCALE + 0.05,
            (255, 255, 255),
            FONT_THICKNESS + 1,
            cv2.LINE_AA,
        )

        # Строка на каждый класс
        for i, cls in enumerate(CLASS_NAMES):
            cnt = report.counts.get(cls, 0)
            pct = report.percentages.get(cls, 0.0)
            color = self.colors.get(cls, (200, 200, 200))
            text = f"{ru_names.get(cls, cls)}: {cnt} ({pct:.1f}%)"
            y_pos = y0 + padding + (i + 2) * line_height

            # Цветной маркер класса
            cv2.rectangle(
                image,
                (x0 + padding, y_pos - 10),
                (x0 + padding + 12, y_pos + 2),
                color,
                cv2.FILLED,
            )
            cv2.putText(
                image,
                text,
                (x0 + padding + 18, y_pos),
                self.font,
                FONT_SCALE,
                (230, 230, 230),
                FONT_THICKNESS,
                cv2.LINE_AA,
            )

        return image