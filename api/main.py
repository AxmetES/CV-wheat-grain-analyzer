import os

from fastapi import FastAPI, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session
from typing import Optional
from ultralytics import YOLO
import cv2
import numpy as np
import base64
from datetime import datetime
from huggingface_hub import hf_hub_download

from .crud import save_analysis
from .database import get_db, init_models
from . import crud, schemas
from config import settings

# models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Wheat Grain Analyzer API")

MODEL_PATH = 'models/best.pt'

BAD_THRESHOLD = 30
HF_TOKEN = settings.HF_TOKEN

@app.get("/")
def root():
    return {"message": "Wheat Grain Analyzer API работает!"}


@app.on_event("startup")
async def startup():
    print(f"🚀 Запускаю API и загружаю модель...")
    await init_models()
    if not os.path.exists(MODEL_PATH):
        print("⏳ Скачиваю модель с Hugging Face...")
        os.makedirs('models', exist_ok=True)
        hf_hub_download(
            repo_id="devmanAI84/wheat_grain_analyzer",
            filename="best.pt",
            local_dir="models/",
            token=HF_TOKEN
        )
        print("✅ Модель скачана!")

    global model
    model = YOLO(MODEL_PATH)
    print(f"✅ Модель загружена: {MODEL_PATH}")


@app.post("/analyze", response_model=schemas.AnalyzeResponse)
async def analyze(
    image: UploadFile = File(...),
    user_id: Optional[str] = Form(None),
    username: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    contents = await image.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    results = model.predict(img, conf=0.5, iou=0.5, verbose=False)
    r = results[0]

    counts = {'bad seed': 0, 'healthy seed': 0, 'impurity': 0}
    for cls in r.boxes.cls.tolist():
        name = r.names[int(cls)]
        if name in counts:
            counts[name] += 1

    total = sum(counts.values())
    bad_pct = (counts['bad seed'] + counts['impurity']) / total * 100 if total > 0 else 0
    verdict = "ОТКЛОНЕНА" if bad_pct > BAD_THRESHOLD else "ПРИНЯТА"

    annotated = r.plot()
    _, buffer = cv2.imencode('.jpg', annotated)
    img_base64 = base64.b64encode(buffer).decode('utf-8')

    await save_analysis(db, {
        "user_id": user_id,
        "username": username,
        "total": total,
        "healthy": counts['healthy seed'],
        "bad": counts['bad seed'],
        "impurity": counts['impurity'],
        "bad_percent": bad_pct,
        "verdict": verdict,
    })

    return schemas.AnalyzeResponse(
        timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        total=total,
        counts=schemas.CountsSchema(
            healthy_seed=counts['healthy seed'],
            bad_seed=counts['bad seed'],
            impurity=counts['impurity'],
        ),
        bad_percent=round(bad_pct, 1),
        verdict=verdict,
        image_base64=img_base64,
    )


@app.get("/history", response_model=list[schemas.AnalysisResultResponse])
def get_history(
    user_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    return crud.get_results(db, user_id=user_id, skip=skip, limit=limit)


@app.delete("/history/{result_id}")
def delete_result(result_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_result(db, result_id)
    if not deleted:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return {"detail": "Удалено"}
