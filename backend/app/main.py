from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn
import io
import traceback
import logging

from app.api_routes import analyze_endpoint

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="HealthGuard AI - Backend")

# Allow CORS for dev (adjust in prod)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "HealthGuard AI Backend"}

@app.post("/analyze")
async def analyze(
    name: Optional[str] = Form(None),
    age: Optional[int] = Form(None),
    gender: Optional[str] = Form(None),
    height: Optional[float] = Form(None),
    weight: Optional[float] = Form(None),
    systolic_bp: Optional[float] = Form(None),
    diastolic_bp: Optional[float] = Form(None),
    smoker: Optional[str] = Form(None),
    activity: Optional[str] = Form(None),
    lifestyle_text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    """
    Single endpoint to accept form fields + optional image file.
    Returns:
      - prediction: risk score (0-1)
      - advice: LLM-generated advice
      - vision: label/confidence for uploaded image (if any)
      - explainability: png image bytes base64-encoded (SHAP plot or placeholder)
    """
    try:
        image_bytes = None
        if file:
            image_bytes = await file.read()

        payload = {
            "name": name,
            "age": age,
            "gender": gender,
            "height": height,
            "weight": weight,
            "systolic_bp": systolic_bp,
            "diastolic_bp": diastolic_bp,
            "smoker": smoker,
            "activity": activity,
            "lifestyle_text": lifestyle_text,
        }
        
        logger.info(f"Received analysis request with payload: {payload}")

        result = await analyze_endpoint(payload, image_bytes)
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)



