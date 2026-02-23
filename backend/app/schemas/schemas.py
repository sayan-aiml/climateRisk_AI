from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
import json


class UserBase(BaseModel):
    email: str
    first_name: str
    last_name: str
    company: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(UserBase):
    id: UUID
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class LocationBase(BaseModel):
    name: str
    address: Optional[str] = None
    city: str
    state: str
    pincode: Optional[str] = None
    latitude: float
    longitude: float
    elevation: Optional[float] = None
    area_sq_km: Optional[float] = None
    population: Optional[int] = None


class LocationCreate(LocationBase):
    pass


class LocationResponse(LocationBase):
    id: UUID
    country: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class RiskAssessmentBase(BaseModel):
    location_id: UUID
    risk_score: float = Field(..., ge=0, le=1)
    risk_level: str = Field(..., regex=r'^(low|medium|high|critical)$')
    confidence_score: Optional[float] = Field(None, ge=0, le=1)
    model_version: Optional[str] = None


class FloodRiskCreate(BaseModel):
    location_id: UUID
    rainfall_intensity: Optional[float] = None
    drainage_efficiency: Optional[float] = Field(None, ge=0, le=1)
    terrain_slope: Optional[float] = None
    soil_permeability: Optional[float] = None
    land_use_type: Optional[str] = None
    elevation_difference: Optional[float] = None
    flood_probability_5y: Optional[float] = Field(None, ge=0, le=1)
    flood_probability_20y: Optional[float] = Field(None, ge=0, le=1)
    features_used: Optional[Dict[str, Any]] = None


class FloodRiskResponse(RiskAssessmentBase):
    id: UUID
    assessment_date: datetime
    rainfall_intensity: Optional[float] = None
    drainage_efficiency: Optional[float] = None
    terrain_slope: Optional[float] = None
    soil_permeability: Optional[float] = None
    land_use_type: Optional[str] = None
    elevation_difference: Optional[float] = None
    flood_probability_5y: Optional[float] = None
    flood_probability_20y: Optional[float] = None
    features_used: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class HeatRiskCreate(BaseModel):
    location_id: UUID
    surface_temp_day: Optional[float] = None
    surface_temp_night: Optional[float] = None
    air_temp_day: Optional[float] = None
    air_temp_night: Optional[float] = None
    green_cover_percent: Optional[float] = Field(None, ge=0, le=100)
    building_density: Optional[float] = Field(None, ge=0, le=100)
    pavement_area: Optional[float] = Field(None, ge=0, le=100)
    water_bodies: Optional[float] = Field(None, ge=0, le=100)
    heat_island_intensity: Optional[float] = None
    cooling_hours: Optional[float] = None


class HeatRiskResponse(BaseModel):
    id: UUID
    location_id: UUID
    assessment_date: datetime
    surface_temp_day: Optional[float] = None
    surface_temp_night: Optional[float] = None
    air_temp_day: Optional[float] = None
    air_temp_night: Optional[float] = None
    green_cover_percent: Optional[float] = None
    building_density: Optional[float] = None
    pavement_area: Optional[float] = None
    water_bodies: Optional[float] = None
    heat_risk_score: float
    heat_risk_level: str
    heat_island_intensity: Optional[float] = None
    cooling_hours: Optional[float] = None
    confidence_score: Optional[float] = None
    model_version: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class CVICreate(BaseModel):
    location_id: UUID
    cvi_score: float = Field(..., ge=0, le=1)
    flood_component: Optional[float] = Field(None, ge=0, le=1)
    heat_component: Optional[float] = Field(None, ge=0, le=1)
    drought_component: Optional[float] = Field(None, ge=0, le=1)
    storm_component: Optional[float] = Field(None, ge=0, le=1)
    adaptation_readiness: Optional[float] = Field(None, ge=0, le=1)
    socioeconomic_factor: Optional[float] = Field(None, ge=0, le=1)
    infrastructure_quality: Optional[float] = Field(None, ge=0, le=1)


class CVIResponse(BaseModel):
    id: UUID
    location_id: UUID
    assessment_date: datetime
    cvi_score: float
    flood_component: Optional[float] = None
    heat_component: Optional[float] = None
    drought_component: Optional[float] = None
    storm_component: Optional[float] = None
    overall_risk_level: str
    adaptation_readiness: Optional[float] = None
    socioeconomic_factor: Optional[float] = None
    infrastructure_quality: Optional[float] = None
    confidence_score: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class PortfolioCreate(BaseModel):
    portfolio_name: str
    locations: List[UUID]  # List of location IDs
    location_values: Optional[Dict[str, float]] = None  # Optional monetary values


class PortfolioResponse(BaseModel):
    id: UUID
    user_id: UUID
    portfolio_name: str
    location_count: int
    total_value: Optional[float] = None
    avg_risk_score: float
    high_risk_percentage: float
    flood_risk_exposure: Optional[float] = None
    heat_risk_exposure: Optional[float] = None
    climate_vulnerability: Optional[float] = None
    risk_distribution: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[str]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class RiskScoreRequest(BaseModel):
    latitude: float
    longitude: float
    radius_km: Optional[float] = Field(1.0, ge=0.1, le=10.0)  # Search radius
    include_detailed: Optional[bool] = False  # Include detailed breakdown


class RiskScoreResponse(BaseModel):
    location: LocationResponse
    flood_risk: Optional[FloodRiskResponse] = None
    heat_risk: Optional[HeatRiskResponse] = None
    cvi: Optional[CVIResponse] = None
    overall_risk_level: str
    recommendation: str
    last_updated: datetime


class PortfolioRiskRequest(BaseModel):
    portfolio_id: UUID
    risk_horizon_years: Optional[int] = Field(5, ge=1, le=20)
    scenario_type: Optional[str] = Field("moderate", regex=r'^(optimistic|moderate|pessimistic)$')


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[UUID] = None


class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
    error_code: Optional[str] = None


class HealthCheck(BaseModel):
    status: str
    timestamp: datetime
    version: str
    database_connected: bool
    redis_connected: bool