# Система анализа качества пшеничных зёрен

Микросервисное приложение для автоматического анализа фотографий партий пшеницы.  
Модель YOLOv8 обнаруживает каждое зерно и классифицирует его по трём классам.  
Результат доступен через REST API и Telegram-бота.

---

## Архитектура

```
┌─────────────┐      HTTP    ┌────────────────┐      ┌──────────────┐
│ Telegram Bot│ ──────────►  │  FastAPI (API) │ ──►  │  PostgreSQL  │
│  (tg_bot/)  │              │    (api/)      │      │   (история)  │
└─────────────┘              └────────────────┘      └──────────────┘
                                      │
                              YOLOv8 (best.pt)
                          (HuggingFace Hub при старте)
```

| Сервис | Описание |
|--------|----------|
| `api` | FastAPI-сервер: детекция зёрен, сохранение истории |
| `bot` | Telegram-бот: принимает фото и возвращает результат |
| `postgres` | PostgreSQL: хранит историю всех анализов |

---

## Классы зёрен

| Класс | Описание |
|-------|----------|
| `healthy seed` | Здоровое, неповреждённое зерно |
| `bad seed` | Зерно с повреждениями, плесенью или инфекцией |
| `impurity` | Посторонние объекты (семена сорняков, камни и т.п.) |

**Вердикт:** партия считается **ОТКЛОНЕНА**, если доля брака (`bad seed` + `impurity`) превышает 30%.

---

## Требования

- Docker и Docker Compose
- Токен Telegram-бота (`@BotFather`)
- Токен Hugging Face (для загрузки модели `devmanAI84/wheat_grain_analyzer`)

---

## Установка и запуск

**1. Склонировать репозиторий**

```bash
git clone <repo-url>
cd wheat_grain_analyzer
```

**2. Создать файл `.env`** на основе примера ниже:

```env
TG_TOKEN=your_telegram_bot_token
HF_TOKEN=your_huggingface_token

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=wheat_db
POSTGRES_USER=wheat_user
POSTGRES_PASSWORD=wheat_pass

API_URL=http://api:8000/analyze
```

**3. Запустить все сервисы**

```bash
docker compose up --build
```

При первом запуске API автоматически скачает модель `best.pt` с Hugging Face Hub.

---

## API эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/` | Проверка работоспособности |
| `POST` | `/analyze` | Анализ фото зерна |
| `GET` | `/history` | История анализов |
| `DELETE` | `/history/{id}` | Удалить запись |

### POST /analyze

Принимает `multipart/form-data`:

| Поле | Тип | Описание |
|------|-----|----------|
| `image` | file | Фото зёрен (jpg/png) |
| `user_id` | string (опц.) | ID пользователя Telegram |
| `username` | string (опц.) | Username пользователя Telegram |

Пример ответа:

```json
{
  "timestamp": "2026-05-15 12:00:00",
  "total": 120,
  "counts": {
    "healthy_seed": 95,
    "bad_seed": 18,
    "impurity": 7
  },
  "bad_percent": 20.8,
  "verdict": "ПРИНЯТА",
  "image_base64": "..."
}
```

---

## Telegram-бот

1. Найдите бота в Telegram.
2. Отправьте `/start`.
3. Отправьте фото зёрен пшеницы.
4. Получите аннотированное изображение и статистику.

---

## Конфигурация модели

| Параметр | Значение | Описание |
|----------|----------|----------|
| `conf` | `0.5` | Минимальная уверенность детекции |
| `iou` | `0.5` | Порог IoU для NMS |
| `BAD_THRESHOLD` | `30%` | Порог отклонения партии |
| Модель | `devmanAI84/wheat_grain_analyzer` | HuggingFace репозиторий |

---

## Структура проекта

```
wheat_grain_analyzer/
├── api/
│   ├── main.py          # FastAPI приложение
│   ├── models.py        # SQLAlchemy модели
│   ├── schemas.py       # Pydantic схемы
│   ├── crud.py          # Операции с БД
│   ├── database.py      # Подключение к PostgreSQL
│   └── Dockerfile
├── tg_bot/
│   ├── telegram_bot.py  # Telegram-бот
│   └── Dockerfile
├── models/              # Веса YOLOv8 (best.pt)
├── notebooks/           # Jupyter-ноутбуки (обучение, EDA)
├── results/             # Примеры результатов
├── config.py            # Общая конфигурация
├── requirements.txt
├── docker-compose.yml
└── .env                 # Переменные окружения (не коммитить!)
```
