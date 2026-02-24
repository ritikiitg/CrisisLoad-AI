"""
CrisisLoad AI — ML Prediction Engine
Loads the trained model and provides prediction functions.
"""

import os
import joblib
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "overload_model.joblib")

FEATURE_COLUMNS = [
    "bed_occupancy_rate",
    "icu_usage_rate",
    "er_inflow_rate",
    "ambulance_rate",
    "supply_remaining_percent",
    "staff_availability_ratio",
    "infrastructure_risk_score",
]

_model = None


def load_model():
    """Load the trained model from disk."""
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Model not found at {MODEL_PATH}. Run 'python train_model.py' first."
            )
        _model = joblib.load(MODEL_PATH)
        print(f"✅ ML model loaded from: {MODEL_PATH}")
    return _model


def classify_risk(probability):
    """Classify risk level based on overload probability."""
    if probability >= 0.70:
        return "Red"
    elif probability >= 0.40:
        return "Amber"
    else:
        return "Green"


def predict_overload(metrics: dict) -> dict:
    """
    Predict hospital overload probability.

    Args:
        metrics: dict with keys matching FEATURE_COLUMNS

    Returns:
        dict with overload_probability and risk_level
    """
    model = load_model()

    features = np.array([[metrics[col] for col in FEATURE_COLUMNS]])
    probability = float(model.predict_proba(features)[0][1])
    risk_level = classify_risk(probability)

    return {
        "overload_probability": round(probability, 4),
        "risk_level": risk_level,
        "confidence": round(max(probability, 1 - probability), 4),
        "features_used": {col: round(metrics[col], 4) for col in FEATURE_COLUMNS},
    }


def predict_batch(metrics_list: list) -> list:
    """Predict overload for multiple hospitals at once."""
    model = load_model()

    features = np.array([
        [m[col] for col in FEATURE_COLUMNS]
        for m in metrics_list
    ])

    probabilities = model.predict_proba(features)[:, 1]

    results = []
    for i, prob in enumerate(probabilities):
        prob_float = float(prob)
        results.append({
            "overload_probability": round(prob_float, 4),
            "risk_level": classify_risk(prob_float),
            "confidence": round(max(prob_float, 1 - prob_float), 4),
        })

    return results
