import logging
from pathlib import Path

import joblib
import numpy as np

from app.core.config import get_settings

logger = logging.getLogger(__name__)

SKILL_MAP = {"Entry": 1, "Semi-Skilled": 2, "Skilled": 3, "Highly Skilled": 4}
COMPLEXITY_MAP = {"simple": 1, "medium": 2, "complex": 3}
URGENCY_MAP = {"low": 1, "medium": 2, "high": 3}
PAYMENT_UNIT_MAP = {
    "per delivery": 0,
    "per hour": 1,
    "per item": 2,
    "per km": 3,
    "per project": 4,
    "per repair": 5,
    "per service": 6,
    "per sq. ft": 7,
    "per task": 8,
    "per unit": 9,
}
FEATURES = [
    "experience_years",
    "skill_tier_enc",
    "reputation_score",
    "complexity_enc",
    "urgency_enc",
    "distance_km",
    "payment_unit_enc",
]


class WageModelService:
    _instance = None
    _model = None
    _loaded: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self) -> None:
        if self._loaded:
            return
        self._loaded = True
        settings = get_settings()
        path: Path = settings.resolved_model_path
        if path.exists():
            try:
                self._model = joblib.load(path)
                logger.info("Loaded wage model from %s", path)
            except Exception as exc:
                logger.warning("Failed to load model from %s: %s", path, exc)
                self._model = None
        else:
            logger.warning("Model file not found at %s — using heuristic fallback", path)
            self._model = None

    def predict(self, payload: dict) -> tuple[float, str]:
        self.load()
        skill_enc = SKILL_MAP.get(payload.get("skill_tier", "Semi-Skilled"), 2)
        complexity_enc = COMPLEXITY_MAP.get(
            str(payload.get("complexity", "medium")).lower(), 2
        )
        urgency_enc = URGENCY_MAP.get(
            str(payload.get("urgency_level", "medium")).lower(), 2
        )
        payment_enc = PAYMENT_UNIT_MAP.get(
            str(payload.get("payment_unit", "per hour")).lower(), 1
        )

        row = np.array(
            [[
                float(payload.get("experience_years", 0)),
                skill_enc,
                float(payload.get("reputation_score", 3)),
                complexity_enc,
                urgency_enc,
                float(payload.get("distance_km", 0)),
                payment_enc,
            ]]
        )

        if self._model is not None:
            try:
                # Use DataFrame with named features to match training format
                try:
                    import pandas as pd
                    df = pd.DataFrame([{
                        "experience_years": float(payload.get("experience_years", 0)),
                        "skill_tier_enc": skill_enc,
                        "reputation_score": float(payload.get("reputation_score", 3)),
                        "complexity_enc": complexity_enc,
                        "urgency_enc": urgency_enc,
                        "distance_km": float(payload.get("distance_km", 0)),
                        "payment_unit_enc": payment_enc,
                    }])
                    pred = float(self._model.predict(df)[0])
                except ImportError:
                    pred = float(self._model.predict(row)[0])
                return round(pred, 2), "random_forest"
            except Exception as exc:
                logger.error("Model prediction error: %s", exc)

        # Calibrated heuristic fallback
        base = 200 + float(payload.get("experience_years", 0)) * 15
        base += skill_enc * 80
        base += float(payload.get("reputation_score", 3)) * 30
        base += complexity_enc * 50
        base += urgency_enc * 40
        min_wage = get_settings().URBAN_MIN_WAGE
        return round(max(base, min_wage), 2), "heuristic_fallback"


wage_model_service = WageModelService()
