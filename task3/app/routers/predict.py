import os

from fastapi import APIRouter, HTTPException, Request

from app.schemas.predict import PredictRequest, PredictResponse

predict_router = APIRouter(tags=["predict"])


@predict_router.post("/predict", response_model=PredictResponse)
def predict(body: PredictRequest, request: Request) -> PredictResponse:
    m = getattr(request.app.state, "priority_model", None)
    if m is None:
        path = os.environ.get("MODEL_DIR", "models/task_priority")
        raise HTTPException(
            status_code=503,
            detail=f"Model not loaded. Train and save to {path} (see scripts/train.py).",
        )
    prob = float(m.predict([body.task_description], verbose=0)[0][0])
    label = "high" if prob >= 0.5 else "low"
    return PredictResponse(priority=label)
