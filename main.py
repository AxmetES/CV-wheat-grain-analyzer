"""
Точка входа: запуск анализа качества пшеничных зёрен на одном изображении
или на всех файлах в папке.

Использование:
    python main.py --image data/samples/photo.jpg
    python main.py --folder data/samples/
"""

import argparse
import sys
from pathlib import Path

import cv2

from config import IMAGES_OUT_DIR, REPORTS_DIR, SAMPLES_DIR
from src.detector import GrainDetector
from src.classifier import GrainClassifier
from src.analyzer import GrainAnalyzer
from src.visualizer import GrainVisualizer


def process_image(
    image_path: Path,
    detector: GrainDetector,
    classifier: GrainClassifier,
    analyzer: GrainAnalyzer,
    visualizer: GrainVisualizer,
) -> None:
    """
    Полный цикл обработки одного изображения:
      1. Загрузка изображения
      2. Детекция зёрен (YOLOv8)
      3. Уточнение классификации
      4. Подсчёт статистики
      5. Сохранение аннотированного изображения и отчёта

    :param image_path: Путь к исходному фото.
    :param detector:   Экземпляр GrainDetector.
    :param classifier: Экземпляр GrainClassifier.
    :param analyzer:   Экземпляр GrainAnalyzer.
    :param visualizer: Экземпляр GrainVisualizer.
    """
    print(f"Обрабатываю: {image_path.name}")

    # Загрузка изображения
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"  [!] Не удалось открыть файл: {image_path}", file=sys.stderr)
        return

    # Детекция
    detections = detector.detect(image)
    print(f"  Найдено объектов: {len(detections)}")

    # Классификация
    detections = classifier.classify_batch(image, detections)

    # Статистика
    report = analyzer.analyze(detections, image_path)
    print(report.to_text())

    # Сохранение аннотированного изображения
    annotated = visualizer.draw(image, report)
    out_image = IMAGES_OUT_DIR / f"{image_path.stem}_annotated{image_path.suffix}"
    visualizer.save(annotated, out_image)

    # Сохранение отчёта
    out_report = REPORTS_DIR / image_path.stem
    analyzer.save_report(report, out_report)

    print(f"  Изображение: {out_image}")
    print(f"  Отчёт:       {out_report}.txt / .json\n")


def main() -> None:
    """Разбирает аргументы командной строки и запускает обработку."""
    parser = argparse.ArgumentParser(
        description="Анализ качества пшеничных зёрен с помощью YOLOv8"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--image", type=Path, help="Путь к одному изображению"
    )
    group.add_argument(
        "--folder",
        type=Path,
        default=SAMPLES_DIR,
        help="Папка с изображениями (по умолчанию: data/samples/)",
    )
    args = parser.parse_args()

    # Инициализация компонентов пайплайна
    detector   = GrainDetector()
    classifier = GrainClassifier()
    analyzer   = GrainAnalyzer()
    visualizer = GrainVisualizer()

    if args.image:
        # Обработка одного файла
        process_image(args.image, detector, classifier, analyzer, visualizer)
    else:
        # Обработка всех поддерживаемых изображений в папке
        extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}
        images = [
            p for p in args.folder.iterdir()
            if p.suffix.lower() in extensions
        ]
        if not images:
            print(f"Изображения не найдены в папке: {args.folder}")
            return
        for img_path in sorted(images):
            process_image(img_path, detector, classifier, analyzer, visualizer)


if __name__ == "__main__":
    main()
