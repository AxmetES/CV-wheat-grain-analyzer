"""
Конфигурация проекта: пути, пороги, названия классов.
"""
import os
from pathlib import Path
from environs import Env

env = Env()
env.read_env(os.path.join(os.path.dirname(__file__), '.env'))


# ---------------------------------------------------------------------------
# Корневая директория проекта
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent

# ---------------------------------------------------------------------------
# Пути к данным
# ---------------------------------------------------------------------------
DATA_DIR        = BASE_DIR / "data"
RAW_DIR         = DATA_DIR / "raw"
ANNOTATED_DIR   = DATA_DIR / "annotated"
SAMPLES_DIR     = DATA_DIR / "samples"

# ---------------------------------------------------------------------------
# Путь к модели
# ---------------------------------------------------------------------------
MODELS_DIR  = BASE_DIR / "models"
MODEL_PATH  = MODELS_DIR / "best.pt"

# ---------------------------------------------------------------------------
# Пути к результатам
# ---------------------------------------------------------------------------
RESULTS_DIR     = BASE_DIR / "results"
IMAGES_OUT_DIR  = RESULTS_DIR / "images"
REPORTS_DIR     = RESULTS_DIR / "reports"

# ---------------------------------------------------------------------------
# Классы зёрен
# ---------------------------------------------------------------------------
CLASS_NAMES: list[str] = [
    "healthy",   # здоровое зерно
    "damaged",   # повреждённое зерно
    "sprouted",  # проросшее зерно
    "foreign",   # примесь (посторонний объект)
]

# Цвета bounding-box для каждого класса (BGR для OpenCV)
CLASS_COLORS: dict[str, tuple[int, int, int]] = {
    "healthy":  (0,   200,  0),    # зелёный
    "damaged":  (0,   0,    220),  # красный
    "sprouted": (0,   165,  255),  # оранжевый
    "foreign":  (180, 0,    180),  # фиолетовый
}

# ---------------------------------------------------------------------------
# Параметры детекции
# ---------------------------------------------------------------------------
THRESHOLD: float = 0.5   # минимальная уверенность для принятия детекции
IOU_THRESHOLD: float = 0.45  # порог пересечения областей (NMS)

# ---------------------------------------------------------------------------
# Параметры аннотирования изображений
# ---------------------------------------------------------------------------
BOX_THICKNESS: int = 2
FONT_SCALE: float = 0.55
FONT_THICKNESS: int = 1


class Settings:
    def __init__(self):
        self.TG_TOKEN: str = env.str("TG_TOKEN")
        self.HF_TOKEN: str = env.str("HF_TOKEN")

        self.DB_HOST = env.str("POSTGRES_HOST")
        self.DB_PORT = env.int("POSTGRES_PORT")
        self.DB_NAME = env.str("POSTGRES_DB")
        self.DB_USER = env.str("POSTGRES_USER")
        self.DB_PASSWORD = env.str("POSTGRES_PASSWORD")
        self.DATABASE_URL = f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

        self.API_URL = env.str("API_URL")

settings = Settings()
