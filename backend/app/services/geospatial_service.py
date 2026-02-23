import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.geometry import Point, Polygon
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2.shape import to_shape, from_shape
from typing import List, Tuple, Optional
import numpy as np
from app.models.models import Location
from app.schemas.schemas import LocationCreate, LocationResponse
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class GeospatialService:
    """Service for geospatial operations and location management"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_location(self, location_data: LocationCreate) -> Location:
        """Create a new location with geospatial data"""
        # Create point geometry
        point = Point(location_data.longitude, location_data.latitude)
        
        # Create location object
        location = Location(
            name=location_data.name,
            address=location_data.address,
            city=location_data.city,
            state=location_data.state,
            pincode=location_data.pincode,
            latitude=location_data.latitude,
            longitude=location_data.longitude,
            geometry=from_shape(point, srid=4326),
            elevation=location_data.elevation,
            area_sq_km=location_data.area_sq_km,
            population=location_data.population
        )
        
        self.db.add(location)
        self.db.commit()
        self.db.refresh(location)
        return location
    
    def get_location_by_id(self, location_id: str) -> Optional[Location]:
        """Get location by ID"""
        return self.db.query(Location).filter(Location.id == location_id).first()
    
    def get_locations_near_point(self, latitude: float, longitude: float, radius_km: float = 1.0) -> List[Location]:
        """Get locations within a radius of a point"""
        # Convert radius to degrees (approximate)
        radius_degrees = radius_km / 111.0  # Rough conversion
        
        # Create bounding box
        point = Point(longitude, latitude)
        buffer = point.buffer(radius_degrees)
        
        # Query locations within buffer
        locations = self.db.query(Location).filter(
            func.ST_Intersects(Location.geometry, from_shape(buffer, srid=4326))
        ).all()
        
        return locations
    
    def get_location_by_coordinates(self, latitude: float, longitude: float) -> Optional[Location]:
        """Get location by exact coordinates"""
        point = Point(longitude, latitude)
        location = self.db.query(Location).filter(
            func.ST_DWithin(
                Location.geometry, 
                from_shape(point, srid=4326), 
                0.0001  # Very small tolerance
            )
        ).first()
        return location
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in kilometers using haversine formula"""
        from math import radians, cos, sin, asin, sqrt
        
        # Convert decimal degrees to radians
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        
        # Haversine formula
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371  # Radius of earth in kilometers
        return c * r
    
    def get_elevation_data(self, latitude: float, longitude: float) -> Optional[float]:
        """Get elevation data for a point (placeholder - would integrate with elevation API)"""
        # This would integrate with elevation APIs like:
        # - OpenElevation API
        # - Google Elevation API
        # - NASA SRTM data
        try:
            # Placeholder - return None or use a default dataset
            return None
        except Exception as e:
            logger.error(f"Error getting elevation data: {e}")
            return None
    
    def get_land_use_data(self, latitude: float, longitude: float) -> Optional[str]:
        """Get land use classification for a point"""
        # This would integrate with land use datasets like:
        # - ISRO LULC data
        # - ESA Land Cover
        # - Local municipal data
        try:
            # Placeholder implementation
            return None
        except Exception as e:
            logger.error(f"Error getting land use data: {e}")
            return None
    
    def extract_raster_statistics(self, raster_path: str, geometry: Polygon) -> dict:
        """Extract statistics from raster data within a polygon"""
        try:
            with rasterio.open(raster_path) as src:
                # Mask raster with geometry
                out_image, out_transform = mask(src, [geometry], crop=True)
                out_meta = src.meta.copy()
                
                # Calculate statistics
                valid_data = out_image[out_image != src.nodata]
                if len(valid_data) > 0:
                    stats = {
                        'mean': float(np.mean(valid_data)),
                        'min': float(np.min(valid_data)),
                        'max': float(np.max(valid_data)),
                        'std': float(np.std(valid_data)),
                        'count': int(len(valid_data))
                    }
                else:
                    stats = {
                        'mean': None,
                        'min': None,
                        'max': None,
                        'std': None,
                        'count': 0
                    }
                
                return stats
        except Exception as e:
            logger.error(f"Error extracting raster statistics: {e}")
            return {}
    
    def get_administrative_boundaries(self, latitude: float, longitude: float) -> dict:
        """Get administrative boundaries for a location"""
        # This would integrate with:
        # - OpenStreetMap Nominatim
        # - Google Geocoding API
        # - Local government GIS services
        try:
            # Placeholder - would return administrative hierarchy
            return {
                'district': None,
                'sub_district': None,
                'block': None,
                'village': None
            }
        except Exception as e:
            logger.error(f"Error getting administrative boundaries: {e}")
            return {}
    
    def validate_coordinates(self, latitude: float, longitude: float) -> bool:
        """Validate if coordinates are within India's bounds"""
        # India's approximate bounds
        india_bounds = {
            'min_lat': 6.0,
            'max_lat': 37.0,
            'min_lon': 68.0,
            'max_lon': 98.0
        }
        
        return (india_bounds['min_lat'] <= latitude <= india_bounds['max_lat'] and
                india_bounds['min_lon'] <= longitude <= india_bounds['max_lon'])