"""
Модуль вычисления статистики по результатам детекции и классификации.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from config import CLASS_NAMES


@dataclass
class GrainReport:
    """Итоговый отчёт по одному изображению."""

    image_path: str = ""
    total_grains: int = 0
    counts: dict[str, int] = field(default_factory=dict)
    percentages: dict[str, float] = field(default_factory=dict)
    detections: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Сериализует отчёт в словарь (для записи в JSON)."""
        return {
            "image_path": self.image_path,
            "total_grains": self.total_grains,
            "counts": self.counts,
            "percentages": self.percentages,
        }

    def to_text(self) -> str:
        """Форматирует отчёт в читаемый текстовый вид на русском языке."""
        lines = [
            "=" * 50,
            f"Файл: {self.image_path}",
            f"Всего зёрен: {self.total_grains}",
            "-" * 50,
        ]
        # Названия классов на русском для вывода
        ru_names = {
            "healthy":  "Здоровые",
            "damaged":  "Повреждённые",
            "sprouted": "Проросшие",
            "foreign":  "Примеси",
        }
        for cls in CLASS_NAMES:
            cnt = self.counts.get(cls, 0)
            pct = self.percentages.get(cls, 0.0)
            name = ru_names.get(cls, cls)
            lines.append(f"  {name:<16}: {cnt:>4} шт.  ({pct:.1f}%)")

        lines.append("=" * 50)
        return "\n".join(lines)


class GrainAnalyzer:
    """Вычисляет статистику по списку классифицированных детекций."""

    def __init__(self) -> None:
        self.class_names = CLASS_NAMES

    def analyze(
        self,
        detections: list[dict],
        image_path: str | Path = "",
    ) -> GrainReport:
        """
        Считает количество зёрен каждого класса и их процентное соотношение.

        :param detections:  Список детекций (после classifier.classify_batch).
        :param image_path:  Путь к исходному изображению (для отчёта).
        :return:            Объект GrainReport со статистикой.
        """
        report = GrainReport(
            image_path=str(image_path),
            total_grains=len(detections),
            detections=detections,
        )

        # Подсчёт количества по каждому классу
        counter = Counter(det["label"] for det in detections)
        report.counts = {cls: counter.get(cls, 0) for cls in self.class_names}

        # Вычисление процентов; защита от деления на ноль
        total = report.total_grains or 1
        report.percentages = {
            cls: round(count / total * 100, 2)
            for cls, count in report.counts.items()
        }

        return report

    def save_report(self, report: GrainReport, output_path: str | Path) -> None:
        """
        Сохраняет текстовый отчёт в файл.

        :param report:      Объект GrainReport.
        :param output_path: Путь к выходному .txt-файлу.
        """
        import json

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Текстовый вариант (.txt)
        txt_path = output_path.with_suffix(".txt")
        txt_path.write_text(report.to_text(), encoding="utf-8")

        # JSON-вариант (.json)
        json_path = output_path.with_suffix(".json")
        json_path.write_text(
            json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )