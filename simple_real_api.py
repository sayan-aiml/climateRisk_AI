"""
Simple working API server for real workflow
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Import our real components
from backend.app.services.real_data_processing import RealFloodRiskModel, FeatureEngineeringPipeline

app = FastAPI(title="ClimateRisk AI - Real Workflow API")

# Initialize components
model = RealFloodRiskModel()
pipeline = FeatureEngineeringPipeline()

class LocationRequest(BaseModel):
    latitude: float
    longitude: float
    location_name: str = "Test Location"

@app.get("/")
def root():
    return {
        "message": "ClimateRisk AI - Real 6-Layer Workflow",
        "status": "operational",
        "version": "3.0.0"
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "components": {
            "data_pipeline": "operational",
            "feature_extraction": "active",
            "ml_model": "trained"
        }
    }

@app.get("/api/feature-extraction")
def feature_extraction(latitude: float, longitude: float):
    try:
        features = pipeline.extract_features(latitude, longitude)
        return {
            "success": True,
            "coordinates": {"latitude": latitude, "longitude": longitude},
            "features": features
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/flood-risk")
def flood_risk(request: LocationRequest):
    try:
        prediction = model.predict_flood_risk(request.latitude, request.longitude)
        features = pipeline.extract_features(request.latitude, request.longitude)
        
        return {
            "success": True,
            "location": {
                "name": request.location_name,
                "coordinates": {
                    "latitude": request.latitude,
                    "longitude": request.longitude
                }
            },
            "risk_assessment": {
                "flood_probability": prediction['flood_probability'],
                "risk_level": prediction['risk_level'],
                "confidence": prediction['confidence']
            },
            "features": features
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("🌍 Starting ClimateRisk AI Real Workflow API")
    print("🚀 Port 8003")
    uvicorn.run(app, host="0.0.0.0", port=8003, log_level="info")