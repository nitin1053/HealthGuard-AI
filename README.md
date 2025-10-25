# HealthGuard AI 🏥

An intelligent health assessment and risk analysis platform that combines machine learning, vision AI, and LLM-powered advice to provide personalized health insights.

## Features

- 🧠 **Machine Learning Risk Prediction**: Trained models or heuristic-based health risk assessment
- 👁️ **Vision AI**: Analyze health-related images (food, medical documents, etc.)
- 🤖 **LLM-Powered Advice**: Personalized health recommendations using OpenAI or local models
- 🔬 **Explainable AI**: SHAP-based feature importance visualization
- 📊 **Interactive Dashboard**: Track health metrics over time
- 📈 **Risk Visualization**: Gauge charts and trend analysis
- 💾 **Data Export**: Export health reports as JSON

## Architecture

```
HealthGuard AI/
├── backend/          # FastAPI backend service
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── api_routes.py     # API endpoint handlers
│   │   └── services/
│   │       ├── risk_model.py    # ML risk prediction
│   │       ├── vision.py        # Image analysis
│   │       ├── llm_agent.py     # LLM advice generation
│   │       └── explain.py       # SHAP explainability
│   └── models/       # Trained ML models
├── frontend/         # Streamlit UI
│   └── app.py        # Main application
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. (Optional) Set OpenAI API key for LLM features:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

5. Start the backend server:
```bash
python -m uvicorn app.main:app --reload
```

The backend will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

### Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
```bash
cd frontend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the Streamlit application:
```bash
streamlit run app.py
```

The frontend will be available at `http://localhost:8501`

## Usage

1. **Start both services** (backend and frontend) as described above

2. **Navigate to the app** at `http://localhost:8501`

3. **Complete a Health Assessment**:
   - Fill in personal information and health metrics
   - Optionally upload a health-related image
   - Click "Analyze My Health"

4. **View Results**:
   - Risk score visualization
   - Personalized health advice
   - Explainability plots
   - Image analysis (if uploaded)

5. **Dashboard**: Track your health assessments over time

6. **History**: View past assessments

7. **Settings**: Configure backend URL and manage data

## API Endpoints

### POST /analyze

Analyze health data and optionally an image.

**Form Parameters:**
- `name` (string, optional): Patient name
- `age` (int, optional): Age
- `gender` (string, optional): Gender
- `height` (float, optional): Height in cm
- `weight` (float, optional): Weight in kg
- `systolic_bp` (float, optional): Systolic blood pressure
- `diastolic_bp` (float, optional): Diastolic blood pressure
- `smoker` (string, optional): Smoking status ("true"/"false")
- `activity` (string, optional): Activity level
- `lifestyle_text` (string, optional): Lifestyle description
- `file` (file, optional): Image file to analyze

**Response:**
```json
{
  "prediction": 0.45,
  "model_meta": {
    "model": "tabular_model.joblib",
    "trained": true
  },
  "vision": {
    "label": "food",
    "confidence": 0.92,
    "method": "clip_zero_shot"
  },
  "advice": "Based on your risk score...",
  "explainability_b64": "base64_encoded_png_image"
}
```

## Features in Detail

### Risk Prediction
- Uses trained ML models (if available) or heuristic-based scoring
- Considers age, BMI, blood pressure, smoking status
- Returns risk score (0-1)

### Vision AI
- Analyzes uploaded images (food, medical docs)
- Uses CLIP or custom ResNet models
- Returns classification labels and confidence scores

### LLM Advice
- Generates personalized health recommendations
- Uses OpenAI GPT models or local transformers models
- Considers user lifestyle and risk factors

### Explainability
- SHAP plots for feature importance
- Helps users understand model predictions

## Configuration

### Backend Environment Variables

- `OPENAI_API_KEY`: OpenAI API key for LLM features (optional)
- `HF_FALLBACK_MODEL`: HuggingFace model for local LLM (default: mistralai/Mistral-7B-Instruct)

### Frontend Configuration

The backend URL can be configured in the Settings page (default: `http://localhost:8000`)

## Model Training

To train your own risk prediction model:

1. Prepare training data (CSV with features and labels)
2. Train using scikit-learn or XGBoost
3. Save model as `backend/models/tabular_model.joblib`
4. Optionally, save SHAP background data as `backend/models/shap_background.joblib`

## Troubleshooting

### Backend not connecting
- Ensure backend is running on port 8000
- Check that no firewall is blocking the connection
- Verify the backend URL in Settings

### LLM not working
- Set `OPENAI_API_KEY` environment variable
- Or install transformers library for local models
- Check error messages in backend logs

### Images not analyzing
- Ensure PIL/Pillow is installed
- For CLIP models, transformers library must be installed
- Check image format (PNG, JPG, JPEG supported)

## License

This project is for demonstration and educational purposes.

## Acknowledgments

- Built with FastAPI and Streamlit
- Machine learning using scikit-learn and XGBoost
- Vision AI using CLIP and PyTorch
- Visualization with Plotly and SHAP
