import os
import joblib
import numpy as np
from typing import Tuple, Dict

MODEL_PATH = "models/tabular_model.joblib"
BACKGROUND_PATH = "models/shap_background.joblib"

def compute_bmi(height_cm, weight_kg):
    try:
        return weight_kg / ((height_cm/100.0)**2)
    except:
        return 0.0

def has_trained_model() -> bool:
    return os.path.exists(MODEL_PATH)

def load_model():
    if has_trained_model():
        try:
            return joblib.load(MODEL_PATH)
        except Exception as e:
            # Model compatibility issue - fall back to heuristic
            print(f"Warning: Could not load model due to version mismatch: {e}")
            return None
    return None

# A feature ordering used both at training & inference (must match your training)
FEATURE_ORDER = ["age", "bmi", "smoker", "systolic_bp", "diastolic_bp"]

def features_to_vector(payload: dict):
    # minimal set of features; if missing, fallback to zeros
    age = float(payload.get("age") or 0.0)
    height = float(payload.get("height") or 0.0)
    weight = float(payload.get("weight") or 0.0)
    bmi = compute_bmi(height, weight)
    # for hackathon: we accept 'smoker' boolean in text, or default 0
    smoker = 1.0 if str(payload.get("smoker","")).lower() in ("1","true","yes","y","t") else 0.0
    systolic_bp = float(payload.get("systolic_bp") or 0.0)
    diastolic_bp = float(payload.get("diastolic_bp") or 0.0)
    vec = np.array([[age, bmi, smoker, systolic_bp, diastolic_bp]])
    return vec

def predict_risk(payload: dict) -> Tuple[float, Dict]:
    """
    Returns (score [0..1], meta)
    If model exists (joblib), use it. Otherwise return a simple heuristic.
    """
    model = load_model()
    X = features_to_vector(payload)
    if model is not None:
        try:
            if hasattr(model, "predict_proba"):
                proba = float(model.predict_proba(X)[:,1][0])
            else:
                # fallback for regressors
                proba = float(model.predict(X)[0])
                # clamp
                proba = max(0.0, min(1.0, proba))
            return proba, {"model": "tabular_model.joblib", "trained": True}
        except Exception as e:
            # fallback to heuristic if something goes wrong
            pass

    # Heuristic fallback: BMI & age & smoking
    age = float(payload.get("age") or 30)
    bmi = compute_bmi(float(payload.get("height") or 170), float(payload.get("weight") or 70))
    smoker = 1.0 if str(payload.get("smoker","")).lower() in ("1","true","yes","y","t") else 0.0
    score = 0.01*max(0, age-30) + 0.02*max(0, bmi-22) + 0.25*smoker
    score = max(0.0, min(0.99, score))
    return score, {"model": "heuristic", "trained": False}
