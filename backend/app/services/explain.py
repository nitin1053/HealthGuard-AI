import io
import os
import base64
import matplotlib
# Use non-interactive backend for matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from app.services.risk_model import has_trained_model, load_model, features_to_vector

try:
    import shap, joblib
    SHAP_AVAILABLE = True
except Exception:
    SHAP_AVAILABLE = False

# If you have a real model + shap background, this will generate a real SHAP plot.
# Otherwise it generates a simple placeholder image (bar chart from heuristic).

def shap_explain_or_placeholder(payload: dict) -> bytes:
    """
    Returns PNG bytes (not base64) representing either a SHAP plot or placeholder image.
    """
    # If model & shap available
    if SHAP_AVAILABLE and has_trained_model():
        try:
            model = load_model()
            # try to load a background dataset
            bg_path = "models/shap_background.joblib"
            if os.path.exists(bg_path):
                background = joblib.load(bg_path)
            else:
                # create tiny synthetic background if missing
                background = np.zeros((50,5))
            explainer = shap.TreeExplainer(model)
            X = features_to_vector(payload)
            shap_values = explainer.shap_values(X)
            # build plot
            fig, ax = plt.subplots(figsize=(6,3))
            feature_names = ["age","bmi","smoker","systolic_bp","diastolic_bp"]
            # shap_values may be list for multiclass; pick first or convert
            arr = np.array(shap_values[0]) if isinstance(shap_values, (list, tuple)) else np.array(shap_values)
            vals = arr.flatten()
            inds = np.argsort(-np.abs(vals))[:3]
            names = [feature_names[i] for i in inds]
            scores = vals[inds]
            ax.barh(names[::-1], scores[::-1])
            ax.set_title("Top SHAP Contributions")
            buf = io.BytesIO()
            plt.tight_layout()
            fig.savefig(buf, format="png")
            plt.close(fig)
            buf.seek(0)
            return buf.read()
        except Exception:
            # fallback to placeholder
            pass

    # Placeholder plot: show BMI and age contributions heuristically
    try:
        age = float(payload.get("age") or 30)
        height = float(payload.get("height") or 170)
        weight = float(payload.get("weight") or 70)
        bmi = weight / ((height/100.0)**2) if height>0 else 0.0
        labels = ["age_contrib", "bmi_contrib", "smoker_contrib"]
        vals = [max(0, age-30)*0.01, max(0, bmi-22)*0.02, 0.25*(1 if str(payload.get("smoker","")).lower() in ("1","true","yes","y","t") else 0)]
        fig, ax = plt.subplots(figsize=(6,3))
        ax.barh(labels, vals)
        ax.set_title("Placeholder Explainability (heuristic)")
        buf = io.BytesIO()
        plt.tight_layout()
        fig.savefig(buf, format="png")
        plt.close(fig)
        buf.seek(0)
        return buf.read()
    except Exception as e:
        # Absolute fallback: create a simple 1x1 white PNG
        try:
            fig, ax = plt.subplots(figsize=(1,1))
            ax.text(0.5, 0.5, "No data", ha='center', va='center')
            buf = io.BytesIO()
            fig.savefig(buf, format="png")
            plt.close(fig)
            buf.seek(0)
            return buf.read()
        except:
            # Final fallback
            return b'\x89PNG\r\n\x1a\n'
