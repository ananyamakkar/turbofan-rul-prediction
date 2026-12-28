import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.build_features import SENSORS
from src.predict import predict_rul

app = FastAPI(title="Turbofan RUL API")


class Request(BaseModel):
    readings: list[dict[str, float]]  # one dict per cycle, oldest first


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: Request):
    df = pd.DataFrame(request.readings)
    missing = [s for s in SENSORS if s not in df.columns]
    if df.empty or missing or df[SENSORS].isna().any().any():
        raise HTTPException(422, f"Every cycle needs these sensors: {SENSORS}")
    return {"predicted_rul": round(predict_rul(df), 1)}