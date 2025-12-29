from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import joblib
import uvicorn
from feature_extractor import FeatureExtractor
import pandas as pd
import os

app = FastAPI(title="Phishing URL Detector API")

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all. In prod, strict this.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def read_index():
    return FileResponse('index.html')

# Load artifacts
try:
    print("Loading model...")
    model = joblib.load('phishing_model.joblib')
    # FeatureExtractor now only needs model columns
    extractor = FeatureExtractor()
    print("Model and Feature Extractor loaded successfully.")
except Exception as e:
    print(f"Error loading artifacts: {e}")
    # We don't exit here to allow debugging if needed, but endpoint will fail
    model = None
    extractor = None

class URLRequest(BaseModel):
    url: str

class PredictionResponse(BaseModel):
    url: str
    status: str
    confidence: float
    details: dict = {}

@app.post("/predict")
async def predict(request: URLRequest):
    if not model or not extractor:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Extract features
        features_df = extractor.extract_features(request.url)
        
        # Predict
        # predict_proba returns [prob_0 (Phishing), prob_1 (Safe)]
        probs = model.predict_proba(features_df)[0]
        prediction = model.predict(features_df)[0]
        
        # Based on dataset analysis: 0=Phishing, 1=Safe
        result_label = "Safe" if prediction == 1 else "Phishing"
        confidence = float(probs[1]) if prediction == 1 else float(probs[0])
        
        # Convert features to dict for frontend analysis
        # features_df is a DataFrame with 1 row.
        features_dict = features_df.iloc[0].to_dict()
        
        return {
            "url": request.url,
            "status": result_label,
            "confidence": round(confidence * 100, 2),
            "details": features_dict
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
