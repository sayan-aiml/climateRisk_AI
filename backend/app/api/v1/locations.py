from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.core.database import get_db
from app.services.geospatial_service import GeospatialService
from app.schemas.schemas import LocationCreate, LocationResponse
from app.models.models import Location

router = APIRouter(prefix="/api/v1/locations", tags=["Locations"])

@router.post("/", response_model=LocationResponse)
async def create_location(
    location: LocationCreate,
    db: Session = Depends(get_db)
):
    """Create a new location"""
    try:
        geo_service = GeospatialService(db)
        
        # Validate coordinates are within India
        if not geo_service.validate_coordinates(location.latitude, location.longitude):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coordinates must be within India's boundaries"
            )
        
        # Check if location already exists
        existing_location = geo_service.get_location_by_coordinates(
            location.latitude, location.longitude
        )
        if existing_location:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Location with these coordinates already exists"
            )
        
        # Create new location
        new_location = geo_service.create_location(location)
        return new_location
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating location: {str(e)}"
        )

@router.get("/{location_id}", response_model=LocationResponse)
async def get_location(
    location_id: UUID,
    db: Session = Depends(get_db)
):
    """Get location by ID"""
    try:
        geo_service = GeospatialService(db)
        location = geo_service.get_location_by_id(str(location_id))
        
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Location not found"
            )
        
        return location
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving location: {str(e)}"
        )

@router.get("/", response_model=List[LocationResponse])
async def search_locations(
    latitude: Optional[float] = Query(None, description="Latitude for proximity search"),
    longitude: Optional[float] = Query(None, description="Longitude for proximity search"),
    radius_km: float = Query(1.0, ge=0.1, le=10.0, description="Search radius in kilometers"),
    city: Optional[str] = Query(None, description="Filter by city"),
    state: Optional[str] = Query(None, description="Filter by state"),
    db: Session = Depends(get_db)
):
    """Search for locations with various filters"""
    try:
        # If coordinates provided, search by proximity
        if latitude is not None and longitude is not None:
            geo_service = GeospatialService(db)
            if not geo_service.validate_coordinates(latitude, longitude):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid coordinates"
                )
            
            locations = geo_service.get_locations_near_point(latitude, longitude, radius_km)
            return locations
        
        # Otherwise, filter by city/state
        query = db.query(Location)
        
        if city:
            query = query.filter(Location.city.ilike(f"%{city}%"))
        if state:
            query = query.filter(Location.state.ilike(f"%{state}%"))
        
        locations = query.limit(100).all()  # Limit results
        return locations
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching locations: {str(e)}"
        )

@router.get("/nearby/{latitude}/{longitude}", response_model=List[LocationResponse])
async def get_nearby_locations(
    latitude: float,
    longitude: float,
    radius_km: float = Query(1.0, ge=0.1, le=10.0),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    """Get locations near specific coordinates"""
    try:
        geo_service = GeospatialService(db)
        
        if not geo_service.validate_coordinates(latitude, longitude):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coordinates must be within India"
            )
        
        locations = geo_service.get_locations_near_point(latitude, longitude, radius_km)
        return locations[:limit]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving nearby locations: {str(e)}"
        )