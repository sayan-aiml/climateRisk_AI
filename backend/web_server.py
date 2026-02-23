"""
ClimateRisk AI - Web Server
FastAPI-based web server for the climate risk assessment platform
"""

import sys
import os
sys.path.append('.')

# Import required modules
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List
import uvicorn

# Import our data integration service
from app.services.data_integration import DataAggregator

# Create the FastAPI app
app = FastAPI(
    title='ClimateRisk AI API', 
    version='1.0.0', 
    description='Real-time Climate Risk Assessment Platform'
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Request models
class LocationRequest(BaseModel):
    latitude: float
    longitude: float
    location_name: str = 'Unknown Location'


# Routes
@app.get('/')
def home():
    return {
        'message': 'Welcome to ClimateRisk AI API',
        'version': '1.0.0',
        'description': 'Real-time climate risk assessment platform',
        'endpoints': {
            'GET /docs': 'API documentation',
            'POST /api/risk-assessment': 'Get risk assessment for location',
            'GET /api/test': 'Test API connectivity',
            'GET /api/health': 'Health check'
        }
    }


@app.post('/api/risk-assessment')
def get_risk_assessment(request: LocationRequest):
    try:
        aggregator = DataAggregator()
        climate_data = aggregator.get_comprehensive_climate_data(
            request.latitude, 
            request.longitude
        )
        
        # Calculate risk metrics (similar to our main system)
        current = climate_data['current_conditions']
        metrics = climate_data['derived_metrics']
        
        risk_assessment = {
            'location': {
                'name': request.location_name,
                'latitude': request.latitude,
                'longitude': request.longitude
            },
            'climate_data': climate_data,
            'risk_metrics': {
                'overall_risk_score': metrics['composite_risk_score'],
                'heat_risk': metrics['heat_stress_index'],
                'flood_risk': metrics['rainfall_intensity'] * 0.3 + (current['humidity'] / 100) * 0.2,
                'air_quality_risk': metrics['air_quality_risk'],
                'wind_risk': metrics['wind_stress']
            },
            'risk_level': 'LOW' if metrics['composite_risk_score'] < 0.2 else \
                         'MODERATE' if metrics['composite_risk_score'] < 0.4 else \
                         'ELEVATED' if metrics['composite_risk_score'] < 0.6 else \
                         'HIGH' if metrics['composite_risk_score'] < 0.8 else 'EXTREME'
        }
        
        return risk_assessment
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'Error processing risk assessment: {str(e)}')


@app.get('/api/test')
def test_api():
    try:
        aggregator = DataAggregator()
        climate_data = aggregator.get_comprehensive_climate_data(12.9716, 77.5946)
        return {
            'status': 'API Working',
            'message': 'ClimateRisk AI API is operational',
            'sample_data': {
                'temperature': climate_data['current_conditions']['temperature'],
                'humidity': climate_data['current_conditions']['humidity'],
                'composite_risk_score': climate_data['derived_metrics']['composite_risk_score']
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'API test failed: {str(e)}')


@app.get('/api/health')
def health_check():
    return {'status': 'healthy', 'service': 'ClimateRisk AI API'}


if __name__ == '__main__':
    print('🌍 Starting ClimateRisk AI Web Server...')
    print('✅ FastAPI server initializing...')
    print('✅ Data integration service loaded...')
    print('✅ API endpoints registered...')
    print('🌐 Server starting on http://localhost:8001')
    print('📖 API Documentation available at http://localhost:8001/docs')
    print('⚡ ClimateRisk AI API is ready for real-time assessments!')
    uvicorn.run(app, host='0.0.0.0', port=8001)