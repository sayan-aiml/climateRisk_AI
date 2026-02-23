from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.core.database import Base
import uuid


class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    company = Column(String, nullable=True)
    role = Column(String, default="user")  # user, admin, enterprise
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Location(Base):
    __tablename__ = "locations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    address = Column(String, nullable=True)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    pincode = Column(String, nullable=True)
    country = Column(String, default="India")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    geometry = Column(Geometry('POINT', srid=4326), nullable=False)
    elevation = Column(Float, nullable=True)  # meters
    area_sq_km = Column(Float, nullable=True)
    population = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class FloodRiskAssessment(Base):
    __tablename__ = "flood_risk_assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    assessment_date = Column(DateTime(timezone=True), nullable=False)
    risk_score = Column(Float, nullable=False)  # 0-1 scale
    risk_level = Column(String, nullable=False)  # low, medium, high, critical
    rainfall_intensity = Column(Float, nullable=True)  # mm/hr
    drainage_efficiency = Column(Float, nullable=True)  # 0-1 scale
    terrain_slope = Column(Float, nullable=True)  # degrees
    soil_permeability = Column(Float, nullable=True)  # cm/hr
    land_use_type = Column(String, nullable=True)  # residential, commercial, industrial, etc.
    elevation_difference = Column(Float, nullable=True)  # meters from surrounding areas
    flood_probability_5y = Column(Float, nullable=True)  # 5-year probability
    flood_probability_20y = Column(Float, nullable=True)  # 20-year probability
    confidence_score = Column(Float, nullable=True)  # model confidence 0-1
    model_version = Column(String, nullable=True)
    features_used = Column(JSONB, nullable=True)  # JSON of input features
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class HeatRiskAssessment(Base):
    __tablename__ = "heat_risk_assessments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    assessment_date = Column(DateTime(timezone=True), nullable=False)
    surface_temp_day = Column(Float, nullable=True)  # degrees celsius
    surface_temp_night = Column(Float, nullable=True)  # degrees celsius
    air_temp_day = Column(Float, nullable=True)  # degrees celsius
    air_temp_night = Column(Float, nullable=True)  # degrees celsius
    green_cover_percent = Column(Float, nullable=True)  # 0-100%
    building_density = Column(Float, nullable=True)  # % building footprint
    pavement_area = Column(Float, nullable=True)  # % paved surfaces
    water_bodies = Column(Float, nullable=True)  # % water coverage
    heat_risk_score = Column(Float, nullable=False)  # 0-1 scale
    heat_risk_level = Column(String, nullable=False)  # low, medium, high, critical
    heat_island_intensity = Column(Float, nullable=True)  # degrees above rural areas
    cooling_hours = Column(Float, nullable=True)  # hours below comfort threshold
    confidence_score = Column(Float, nullable=True)  # model confidence 0-1
    model_version = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ClimateVulnerabilityIndex(Base):
    __tablename__ = "climate_vulnerability_indices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    assessment_date = Column(DateTime(timezone=True), nullable=False)
    cvi_score = Column(Float, nullable=False)  # 0-1 scale, combined risk
    flood_component = Column(Float, nullable=True)  # 0-1 contribution
    heat_component = Column(Float, nullable=True)  # 0-1 contribution
    drought_component = Column(Float, nullable=True)  # 0-1 contribution
    storm_component = Column(Float, nullable=True)  # 0-1 contribution
    overall_risk_level = Column(String, nullable=False)  # low, medium, high, critical
    adaptation_readiness = Column(Float, nullable=True)  # 0-1 scale
    socioeconomic_factor = Column(Float, nullable=True)  # 0-1 scale
    infrastructure_quality = Column(Float, nullable=True)  # 0-1 scale
    confidence_score = Column(Float, nullable=True)  # model confidence 0-1
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PortfolioRiskAnalysis(Base):
    __tablename__ = "portfolio_risk_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    portfolio_name = Column(String, nullable=False)
    location_count = Column(Integer, nullable=False)
    total_value = Column(Float, nullable=True)  # monetary value
    avg_risk_score = Column(Float, nullable=False)
    high_risk_percentage = Column(Float, nullable=False)  # % of high/critical locations
    flood_risk_exposure = Column(Float, nullable=True)  # weighted average
    heat_risk_exposure = Column(Float, nullable=True)  # weighted average
    climate_vulnerability = Column(Float, nullable=True)  # weighted CVI
    risk_distribution = Column(JSONB, nullable=True)  # JSON breakdown by risk levels
    recommendations = Column(JSONB, nullable=True)  # JSON array of recommendations
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class ApiUsageLog(Base):
    __tablename__ = "api_usage_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    endpoint = Column(String, nullable=False)
    method = Column(String, nullable=False)
    status_code = Column(Integer, nullable=False)
    response_time_ms = Column(Float, nullable=False)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    request_payload = Column(JSONB, nullable=True)
    response_payload = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())