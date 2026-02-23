from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime
from app.core.database import get_db
from app.services.geospatial_service import GeospatialService
from app.services.flood_risk_model import FloodRiskModel
from app.schemas.schemas import (
    RiskScoreRequest, 
    RiskScoreResponse,
    FloodRiskCreate,
    FloodRiskResponse,
    HeatRiskCreate,
    HeatRiskResponse,
    CVICreate,
    CVIResponse
)
from app.models.models import (
    Location, 
    FloodRiskAssessment, 
    HeatRiskAssessment, 
    ClimateVulnerabilityIndex
)
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/risk", tags=["Risk Assessments"])

# Initialize models (in production, these would be loaded from disk)
flood_model = FloodRiskModel()

@router.post("/score", response_model=RiskScoreResponse)
async def get_risk_score(
    request: RiskScoreRequest,
    db: Session = Depends(get_db)
):
    """Get comprehensive risk score for a location"""
    try:
        geo_service = GeospatialService(db)
        
        # Validate coordinates
        if not geo_service.validate_coordinates(request.latitude, request.longitude):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coordinates must be within India"
            )
        
        # Find or create location
        location = geo_service.get_location_by_coordinates(
            request.latitude, request.longitude
        )
        
        if not location:
            # Create temporary location for assessment
            from app.schemas.schemas import LocationCreate
            location_data = LocationCreate(
                name=f"Assessment Point ({request.latitude:.4f}, {request.longitude:.4f})",
                latitude=request.latitude,
                longitude=request.longitude,
                city="Unknown",
                state="Unknown"
            )
            location = geo_service.create_location(location_data)
        
        # Get existing assessments
        flood_assessment = db.query(FloodRiskAssessment).filter(
            FloodRiskAssessment.location_id == location.id
        ).order_by(FloodRiskAssessment.assessment_date.desc()).first()
        
        heat_assessment = db.query(HeatRiskAssessment).filter(
            HeatRiskAssessment.location_id == location.id
        ).order_by(HeatRiskAssessment.assessment_date.desc()).first()
        
        cvi_assessment = db.query(ClimateVulnerabilityIndex).filter(
            ClimateVulnerabilityIndex.location_id == location.id
        ).order_by(ClimateVulnerabilityIndex.assessment_date.desc()).first()
        
        # If no recent assessments or force refresh, create new ones
        if not flood_assessment or (datetime.utcnow() - flood_assessment.assessment_date).days > 30:
            flood_assessment = await create_flood_assessment_internal(
                location.id, 
                {"latitude": request.latitude, "longitude": request.longitude},
                db
            )
        
        # Determine overall risk level
        risk_scores = []
        if flood_assessment:
            risk_scores.append(flood_assessment.risk_score)
        if heat_assessment:
            risk_scores.append(heat_assessment.heat_risk_score)
        if cvi_assessment:
            risk_scores.append(cvi_assessment.cvi_score)
        
        if risk_scores:
            overall_score = sum(risk_scores) / len(risk_scores)
            if overall_score < 0.3:
                overall_level = "low"
                recommendation = "Low climate risk. Standard due diligence recommended."
            elif overall_score < 0.6:
                overall_level = "medium"
                recommendation = "Moderate climate risk. Enhanced risk management advised."
            elif overall_score < 0.8:
                overall_level = "high"
                recommendation = "High climate risk. Comprehensive risk mitigation required."
            else:
                overall_level = "critical"
                recommendation = "Critical climate risk. Significant investment in adaptation measures needed."
        else:
            overall_level = "unknown"
            recommendation = "Insufficient data for risk assessment."
        
        return RiskScoreResponse(
            location=location,
            flood_risk=flood_assessment,
            heat_risk=heat_assessment,
            cvi=cvi_assessment,
            overall_risk_level=overall_level,
            recommendation=recommendation,
            last_updated=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting risk score: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating risk score: {str(e)}"
        )

@router.post("/flood", response_model=FloodRiskResponse)
async def create_flood_assessment(
    assessment: FloodRiskCreate,
    db: Session = Depends(get_db)
):
    """Create a flood risk assessment"""
    try:
        return await create_flood_assessment_internal(assessment.location_id, assessment.dict(), db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating flood assessment: {str(e)}"
        )

async def create_flood_assessment_internal(location_id: UUID, data: dict, db: Session):
    """Internal function to create flood assessment"""
    # Validate location exists
    location = db.query(Location).filter(Location.id == location_id).first()
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    
    # Prepare features for model
    features = {
        'rainfall_intensity': data.get('rainfall_intensity', 20.0),
        'drainage_efficiency': data.get('drainage_efficiency', 0.6),
        'terrain_slope': data.get('terrain_slope', 1.5),
        'soil_permeability': data.get('soil_permeability', 2.0),
        'elevation_difference': data.get('elevation_difference', 0.5),
        'land_use_intensity': 0.7,  # Default value
        'distance_to_water': 300.0,  # Default value
        'population_density': 8000.0,  # Default value
        'building_density': 0.6,  # Default value
        'historical_flood_frequency': 0.15  # Default value
    }
    
    # Get prediction from model
    prediction = flood_model.predict_risk(features)
    
    # Create assessment record
    flood_assessment = FloodRiskAssessment(
        location_id=location_id,
        assessment_date=datetime.utcnow(),
        risk_score=prediction['risk_score'],
        risk_level=prediction['risk_level'],
        rainfall_intensity=features['rainfall_intensity'],
        drainage_efficiency=features['drainage_efficiency'],
        terrain_slope=features['terrain_slope'],
        soil_permeability=features['soil_permeability'],
        land_use_type=data.get('land_use_type'),
        elevation_difference=features['elevation_difference'],
        flood_probability_5y=data.get('flood_probability_5y'),
        flood_probability_20y=data.get('flood_probability_20y'),
        confidence_score=prediction['confidence_score'],
        model_version=prediction['model_version'],
        features_used=features
    )
    
    db.add(flood_assessment)
    db.commit()
    db.refresh(flood_assessment)
    
    return flood_assessment

@router.get("/flood/{assessment_id}", response_model=FloodRiskResponse)
async def get_flood_assessment(
    assessment_id: UUID,
    db: Session = Depends(get_db)
):
    """Get flood risk assessment by ID"""
    try:
        assessment = db.query(FloodRiskAssessment).filter(
            FloodRiskAssessment.id == assessment_id
        ).first()
        
        if not assessment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Flood assessment not found"
            )
        
        return assessment
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving flood assessment: {str(e)}"
        )

@router.post("/heat", response_model=HeatRiskResponse)
async def create_heat_assessment(
    assessment: HeatRiskCreate,
    db: Session = Depends(get_db)
):
    """Create a heat risk assessment (placeholder implementation)"""
    try:
        # Validate location exists
        location = db.query(Location).filter(Location.id == assessment.location_id).first()
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Location not found"
            )
        
        # Simple heat risk calculation (placeholder)
        # In production, this would use a trained heat risk model
        green_cover_factor = (100 - assessment.green_cover_percent) / 100 if assessment.green_cover_percent else 0.7
        building_density_factor = assessment.building_density / 100 if assessment.building_density else 0.6
        pavement_factor = assessment.pavement_area / 100 if assessment.pavement_area else 0.6
        
        heat_risk_score = (green_cover_factor + building_density_factor + pavement_factor) / 3
        
        if heat_risk_score < 0.3:
            heat_risk_level = "low"
        elif heat_risk_score < 0.6:
            heat_risk_level = "medium"
        elif heat_risk_score < 0.8:
            heat_risk_level = "high"
        else:
            heat_risk_level = "critical"
        
        heat_assessment = HeatRiskAssessment(
            location_id=assessment.location_id,
            assessment_date=datetime.utcnow(),
            surface_temp_day=assessment.surface_temp_day,
            surface_temp_night=assessment.surface_temp_night,
            air_temp_day=assessment.air_temp_day,
            air_temp_night=assessment.air_temp_night,
            green_cover_percent=assessment.green_cover_percent,
            building_density=assessment.building_density,
            pavement_area=assessment.pavement_area,
            water_bodies=assessment.water_bodies,
            heat_risk_score=heat_risk_score,
            heat_risk_level=heat_risk_level,
            heat_island_intensity=assessment.heat_island_intensity,
            cooling_hours=assessment.cooling_hours,
            confidence_score=0.7,  # Placeholder
            model_version="1.0.0"  # Placeholder
        )
        
        db.add(heat_assessment)
        db.commit()
        db.refresh(heat_assessment)
        
        return heat_assessment
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating heat assessment: {str(e)}"
        )