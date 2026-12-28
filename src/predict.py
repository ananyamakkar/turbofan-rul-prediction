import json
from pathlib import Path

import numpy as np
import torch

from src.build_features import SENSORS, WINDOW as AVG_WINDOW
from src.model import load_model

ROOT = Path(__file__).resolve().parents[1]
STATS = json.loads((ROOT / "models" / "scaler_stats.json").read_text())
SEQ_LEN = 30
RUL_CAP = 125.0
MODEL = load_model(ROOT / "models" / "lstm_fd001.pt")


def prepare_window(df):
    """Turn one engine's raw readings (oldest first) into model input."""
    raw = df[SENSORS]
    avg = raw.rolling(AVG_WINDOW, min_periods=1).mean().add_suffix(f"_avg{AVG_WINDOW}")
    features = raw.join(avg)

    lo = np.array([STATS[c]["min"] for c in features.columns])
    hi = np.array([STATS[c]["max"] for c in features.columns])
    values = ((features.to_numpy() - lo) / (hi - lo)).astype("float32")

    if len(values) < SEQ_LEN:  # short history: repeat the first row
        pad = np.repeat(values[:1], SEQ_LEN - len(values), axis=0)
        values = np.vstack([pad, values])

    return values[-SEQ_LEN:]


def predict_rul(df):
    """Predicted remaining cycles for one engine."""
    x = torch.from_numpy(prepare_window(df)).unsqueeze(0)  # add batch dimension
    with torch.no_grad():
        return float(MODEL(x).item() * RUL_CAP)