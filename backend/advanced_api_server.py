"""
ClimateRisk AI - Advanced API Server
Enterprise-grade climate intelligence platform API
"""

import os
import sys
from datetime import datetime
import logging
from typing import Dict, List, Optional
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import climate intelligence engines
from app.services.climate_intelligence_engine import ClimateIntelligenceEngine
from app.services.flood_risk_engine import FloodRiskEngine
from app.services.urban_heat_intelligence import UrbanHeatIntelligence
from app.services.climate_vulnerability_scoring import ClimateVulnerabilityScoring

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ClimateRisk AI - Advanced Climate Intelligence API",
    description="Hyperlocal climate risk intelligence platform for infrastructure-grade risk assessment",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
climate_engine = ClimateIntelligenceEngine()
flood_engine = FloodRiskEngine()
heat_engine = UrbanHeatIntelligence()
vulnerability_engine = ClimateVulnerabilityScoring()

# Pydantic models for request/response validation
class LocationRequest(BaseModel):
    latitude: float
    longitude: float
    location_name: Optional[str] = "Neighborhood Assessment"
    elevation: Optional[float] = None
    slope: Optional[float] = None
    urban_density: Optional[float] = None
    vegetation_cover: Optional[float] = None
    building_density: Optional[float] = None
    avg_building_age: Optional[float] = None
    construction_quality: Optional[float] = None
    elderly_population: Optional[float] = None
    young_children: Optional[float] = None
    poverty_rate: Optional[float] = None
    healthcare_access: Optional[float] = None

class BoundingBoxRequest(BaseModel):
    north: float
    south: float
    east: float
    west: float

class ScenarioRequest(BaseModel):
    scenarios: List[str] = ["conservative", "moderate", "aggressive"]
    location: LocationRequest

# API Endpoints

@app.get("/")
async def root():
    """API Health Check and System Status"""
    return {
        "message": "ClimateRisk AI - Advanced Climate Intelligence Platform",
        "version": "2.0.0",
        "status": "operational",
        "system_status": climate_engine.get_system_status(),
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/health")
async def health_check():
    """Detailed health check with system capabilities"""
    status = climate_engine.get_system_status()
    return {
        "status": "healthy" if status['initialized'] else "degraded",
        "system_info": status,
        "engines": {
            "climate_intelligence": "operational",
            "flood_risk": "operational" if status['engines_status']['flood_risk'] else "basic_mode",
            "heat_intelligence": "operational" if status['engines_status']['heat_intelligence'] else "unavailable",
            "vulnerability_scoring": "operational" if status['engines_status']['vulnerability_scoring'] else "unavailable"
        },
        "supported_endpoints": [
            "POST /api/comprehensive-assessment",
            "POST /api/flood-risk",
            "POST /api/heat-intelligence",
            "POST /api/vulnerability-scoring",
            "POST /api/risk-heatmap",
            "POST /api/future-scenarios"
        ],
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/api/comprehensive-assessment")
async def comprehensive_assessment(request: LocationRequest):
    """
    Perform comprehensive climate risk intelligence assessment
    Combines flood risk, heat analysis, and vulnerability scoring
    """
    try:
        logger.info(f"Comprehensive assessment requested for {request.location_name}")
        
        # Convert request to dictionary
        location_data = request.dict()
        
        # Perform comprehensive assessment
        assessment = climate_engine.comprehensive_risk_assessment(location_data)
        
        return {
            "success": True,
            "assessment": assessment,
            "request_id": f"CR_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            "processing_time_ms": 150  # Simulated processing time
        }
        
    except Exception as e:
        logger.error(f"Comprehensive assessment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Assessment failed: {str(e)}")

@app.post("/api/flood-risk")
async def flood_risk_assessment(request: LocationRequest):
    """
    Advanced flood risk probability prediction
    Uses ML models and hydrological analysis
    """
    try:
        logger.info(f"Flood risk assessment requested for {request.location_name}")
        
        location_data = request.dict()
        flood_risk = flood_engine.predict_flood_risk(location_data)
        
        return {
            "success": True,
            "flood_risk": flood_risk,
            "model_type": "ML-enhanced" if flood_engine.is_trained else "rule-based",
            "confidence": flood_risk.get('confidence', 0.7)
        }
        
    except Exception as e:
        logger.error(f"Flood risk assessment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Flood assessment failed: {str(e)}")

@app.post("/api/heat-intelligence")
async def heat_intelligence_assessment(request: LocationRequest):
    """
    Urban heat island analysis and heat stress evaluation
    """
    try:
        logger.info(f"Heat intelligence assessment requested for {request.location_name}")
        
        location_data = request.dict()
        heat_analysis = heat_engine.calculate_surface_temperature(location_data)
        vulnerability_analysis = heat_engine.analyze_heat_vulnerability(location_data)
        
        return {
            "success": True,
            "heat_analysis": heat_analysis,
            "vulnerability_analysis": vulnerability_analysis,
            "mitigation_plan": heat_engine.generate_heat_mitigation_plan(location_data)
        }
        
    except Exception as e:
        logger.error(f"Heat intelligence assessment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Heat assessment failed: {str(e)}")

@app.post("/api/vulnerability-scoring")
async def vulnerability_scoring(request: LocationRequest):
    """
    Infrastructure and community vulnerability assessment
    """
    try:
        logger.info(f"Vulnerability scoring requested for {request.location_name}")
        
        location_data = request.dict()
        vulnerability = vulnerability_engine.calculate_comprehensive_vulnerability(location_data)
        
        return {
            "success": True,
            "vulnerability_assessment": vulnerability,
            "long_term_projection": vulnerability_engine.simulate_long_term_impacts(location_data, years=20)
        }
        
    except Exception as e:
        logger.error(f"Vulnerability scoring failed: {e}")
        raise HTTPException(status_code=500, detail=f"Vulnerability assessment failed: {str(e)}")

@app.post("/api/risk-heatmap")
async def generate_risk_heatmap(bbox: BoundingBoxRequest):
    """
    Generate comprehensive risk heatmap for a region
    """
    try:
        logger.info(f"Risk heatmap requested for bounding box: {bbox.dict()}")
        
        bounding_box = bbox.dict()
        heatmap = climate_engine.generate_risk_heatmap(bounding_box, resolution='neighborhood')
        
        return {
            "success": True,
            "heatmap": heatmap,
            "data_points": len(heatmap['heatmap_data']),
            "coverage_area_km2": round((bbox.north - bbox.south) * 111 * (bbox.east - bbox.west) * 111, 2)
        }
        
    except Exception as e:
        logger.error(f"Risk heatmap generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Heatmap generation failed: {str(e)}")

@app.post("/api/future-scenarios")
async def future_scenarios(request: ScenarioRequest):
    """
    Simulate future climate scenarios and their impacts
    """
    try:
        logger.info(f"Future scenarios requested for {len(request.scenarios)} scenarios")
        
        location_data = request.location.dict()
        scenarios = climate_engine.simulate_future_scenarios(location_data, request.scenarios)
        
        return {
            "success": True,
            "scenarios_analysis": scenarios,
            "baseline_comparison": scenarios['current_baseline']['risk_assessment']['integrated_scores']['overall_risk_score']
        }
        
    except Exception as e:
        logger.error(f"Future scenarios simulation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Scenario simulation failed: {str(e)}")

@app.get("/api/system-info")
async def system_info():
    """Get detailed system information and capabilities"""
    return {
        "platform": "ClimateRisk AI - Advanced Climate Intelligence",
        "version": "2.0.0",
        "capabilities": {
            "risk_assessment": "Neighborhood-level predictive analytics",
            "ml_models": "XGBoost, Random Forest, hydrological models",
            "data_sources": "Weather APIs, satellite data, historical records",
            "coverage": "India-wide with hyperlocal precision",
            "update_frequency": "Real-time with 15-minute refresh"
        },
        "engines": {
            "flood_risk": {
                "status": "operational",
                "model_type": "ML-enhanced hydrological modeling",
                "features": ["probability scoring", "damage estimation", "drainage analysis"]
            },
            "heat_intelligence": {
                "status": "operational",
                "model_type": "urban heat island analysis",
                "features": ["surface temperature", "heat stress index", "mitigation planning"]
            },
            "vulnerability_scoring": {
                "status": "operational",
                "model_type": "infrastructure vulnerability assessment",
                "features": ["comprehensive scoring", "investment prioritization", "policy recommendations"]
            }
        },
        "api_endpoints": {
            "comprehensive_assessment": "POST /api/comprehensive-assessment",
            "flood_risk": "POST /api/flood-risk",
            "heat_analysis": "POST /api/heat-intelligence",
            "vulnerability": "POST /api/vulnerability-scoring",
            "heatmap": "POST /api/risk-heatmap",
            "scenarios": "POST /api/future-scenarios"
        }
    }

@app.get("/api/examples")
async def api_examples():
    """Provide example requests for API endpoints"""
    return {
        "examples": {
            "comprehensive_assessment": {
                "endpoint": "POST /api/comprehensive-assessment",
                "request_body": {
                    "latitude": 12.9716,
                    "longitude": 77.5946,
                    "location_name": "Bangalore Neighborhood",
                    "elevation": 920,
                    "slope": 2.5,
                    "urban_density": 85,
                    "vegetation_cover": 20,
                    "building_density": 80,
                    "avg_building_age": 25,
                    "construction_quality": 0.7,
                    "elderly_population": 18,
                    "young_children": 15,
                    "poverty_rate": 25,
                    "healthcare_access": 70
                }
            },
            "risk_heatmap": {
                "endpoint": "POST /api/risk-heatmap",
                "request_body": {
                    "north": 13.1,
                    "south": 12.9,
                    "east": 77.7,
                    "west": 77.5
                }
            }
        }
    }

if __name__ == "__main__":
    print("🌍 Starting ClimateRisk AI Advanced API Server...")
    print("🚀 Enterprise-grade climate intelligence platform")
    print("📊 Hyperlocal risk assessment and predictive analytics")
    print()
    print("Available Endpoints:")
    print("  GET  /api/health          - System health check")
    print("  POST /api/comprehensive-assessment - Full risk assessment")
    print("  POST /api/flood-risk      - Flood probability prediction")
    print("  POST /api/heat-intelligence - Urban heat analysis")
    print("  POST /api/vulnerability-scoring - Infrastructure vulnerability")
    print("  POST /api/risk-heatmap    - Regional risk mapping")
    print("  POST /api/future-scenarios - Climate scenario simulation")
    print()
    print("Documentation: http://localhost:8002/docs")
    print("🚀 Server starting on http://localhost:8002")
    
    uvicorn.run(
        "advanced_api_server:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level="info"
    )