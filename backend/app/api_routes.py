from typing import Optional, Dict, Any
import base64
import io
import traceback
import logging

from app.services.risk_model import predict_risk, has_trained_model
from app.services.vision import analyze_image
from app.services.llm_agent import generate_advice
from app.services.explain import shap_explain_or_placeholder

logger = logging.getLogger(__name__)

# Make this async-compatible for future expansion; uses sync services now.
async def analyze_endpoint(payload: Dict[str, Any], image_bytes: Optional[bytes]):
    try:
        # 1) Validate minimal fields
        if not payload.get("age") or not payload.get("height") or not payload.get("weight"):
            # allow call but warn: we'll still proceed with defaults
            pass

        # 2) Predict risk (real model if available else mocked)
        logger.info("Calling predict_risk...")
        pred_score, model_meta = predict_risk(payload)
        logger.info(f"Risk prediction: {pred_score}, model: {model_meta}")

        # 3) Vision analysis
        vision_result = None
        if image_bytes:
            logger.info("Analyzing image...")
            vision_result = analyze_image(image_bytes)
            logger.info(f"Vision result: {vision_result}")

        # 4) Explainability image (SHAP if model present, else placeholder)
        logger.info("Generating explainability plot...")
        explain_png = shap_explain_or_placeholder(payload)
        explain_b64 = base64.b64encode(explain_png).decode("utf-8")
        logger.info("Explainability plot generated")

        # 5) LLM-based advice (pass concise risk summary + user lifestyle)
        risk_summary = f"Predicted risk score: {pred_score:.3f}. Key model: {model_meta.get('model')}"
        logger.info("Generating advice...")
        advice_text = generate_advice(
            user_text=payload.get("lifestyle_text", ""),
            risk_summary=risk_summary,
            payload=payload,
        )
        logger.info("Advice generated")

        return {
            "prediction": round(float(pred_score), 4),
            "model_meta": model_meta,
            "vision": vision_result,
            "advice": advice_text,
            "explainability_b64": explain_b64,
        }
    except Exception as e:
        logger.error(f"Error in analyze_endpoint: {str(e)}")
        logger.error(traceback.format_exc())
        raise
