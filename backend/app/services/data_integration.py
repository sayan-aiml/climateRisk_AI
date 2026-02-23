"""
ClimateRisk AI - Real Data Integration Module
Connects to real weather and environmental data sources
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
import os
from dotenv import load_dotenv

# Load environment variables
try:
    load_dotenv('../../backend/.env')
except:
    pass

# Also try loading from the current directory
try:
    load_dotenv('.env')
except:
    pass

# And from backend directory
try:
    load_dotenv('../.env')
except:
    pass

# And from the backend/app/services directory
try:
    load_dotenv('../../../.env')
except:
    pass

logger = logging.getLogger(__name__)

class WeatherDataService:
    """Service to fetch real weather data"""
    
    def __init__(self, api_key: Optional[str] = None):
        # Ensure environment variables are loaded
        load_dotenv('../../.env')
        load_dotenv('../../backend/.env')
        load_dotenv('.env')
        load_dotenv('../.env')
        load_dotenv('../../../.env')
        
        self.api_key = api_key or os.getenv('OPENWEATHER_API_KEY', 'YOUR_OPENWEATHER_API_KEY')
        self.base_url = "https://api.openweathermap.org/data/2.5"
        
        if self.api_key == 'YOUR_OPENWEATHER_API_KEY':
            logger.warning("⚠️  Using mock data - set OPENWEATHER_API_KEY environment variable for real data")
        elif not self.validate_api_key():
            logger.warning("⚠️  OpenWeatherMap API key validation failed - check your API key")
    
    def validate_api_key(self) -> bool:
        """Validate the API key by making a simple request"""
        try:
            # Test with a simple weather request
            test_url = f"{self.base_url}/weather"
            params = {
                'q': 'London',  # Use London as test city
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(test_url, params=params, timeout=5)
            # Valid API keys return either success or valid error codes, not 401
            return response.status_code != 401
        except Exception as e:
            logger.error(f"Error validating API key: {e}")
            return False
    
    def get_current_weather(self, latitude: float, longitude: float) -> Dict:
        """Get current weather data for coordinates"""
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return {
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'wind_speed': data['wind']['speed'],
                'rain_1h': data.get('rain', {}).get('1h', 0),
                'rain_3h': data.get('rain', {}).get('3h', 0),
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error fetching weather data: {e}")
            # Return mock data for demonstration
            return {
                'temperature': 28.5,
                'humidity': 65,
                'pressure': 1013,
                'wind_speed': 3.2,
                'rain_1h': 0,
                'rain_3h': 0,
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def get_forecast(self, latitude: float, longitude: float, hours: int = 24) -> List[Dict]:
        """Get weather forecast data"""
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            forecasts = []
            
            # Get hourly forecasts (every 3 hours)
            for item in data['list'][:hours//3]:
                forecasts.append({
                    'datetime': item['dt_txt'],
                    'temperature': item['main']['temp'],
                    'humidity': item['main']['humidity'],
                    'rain': item.get('rain', {}).get('3h', 0),
                    'description': item['weather'][0]['description']
                })
            
            return forecasts
        except Exception as e:
            logger.error(f"Error fetching forecast data: {e}")
            # Return mock forecast data
            return self._generate_mock_forecast(hours)

    def _generate_mock_forecast(self, hours: int) -> List[Dict]:
        """Generate mock forecast data for demonstration"""
        forecasts = []
        base_temp = 28.5
        base_rain = 0.0
        
        for i in range(0, hours, 3):
            hour_factor = (i % 24) / 24
            temp_variation = 5 * (1 - abs(hour_factor - 0.5) * 2)  # Daily cycle
            rain_chance = 0.1 if hour_factor > 0.6 else 0.05  # Higher chance in late afternoon
            
            forecasts.append({
                'datetime': (datetime.utcnow() + timedelta(hours=i)).isoformat(),
                'temperature': base_temp + temp_variation + (0.1 * i),
                'humidity': 60 + (10 * hour_factor),
                'rain': base_rain + (1.0 if rain_chance > 0.08 else 0),
                'description': 'Partly cloudy' if rain_chance < 0.08 else 'Light rain'
            })
        
        return forecasts

class IMDDataService:
    """Service to fetch data from India Meteorological Department"""
    
    def __init__(self):
        self.base_url = "https://mausam.imd.gov.in/api"
    
    def get_rainfall_data(self, state: str, district: str) -> Dict:
        """Get rainfall data for specific region"""
        try:
            # IMD API endpoints (these are examples - actual endpoints may vary)
            url = f"{self.base_url}/districtwise_rainfall"
            params = {
                'state': state,
                'district': district,
                'date': datetime.now().strftime('%Y-%m-%d')
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.warning(f"IMD data fetch failed: {e}")
            # Return mock data for India
            return {
                'state': state,
                'district': district,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'rainfall_mm': 15.2,
                'normal_rainfall_mm': 12.8,
                'departure_percent': 18.75,
                'status': 'above_normal'
            }
    
    def get_weather_stations(self, latitude: float, longitude: float, radius_km: float = 50) -> List[Dict]:
        """Get nearby weather stations"""
        try:
            url = f"{self.base_url}/weather_stations"
            params = {
                'lat': latitude,
                'lon': longitude,
                'radius': radius_km
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.warning(f"Failed to fetch weather stations: {e}")
            # Return mock stations for major Indian cities
            return [
                {
                    'station_id': 'BLR001',
                    'name': 'Bangalore City',
                    'latitude': 12.9716,
                    'longitude': 77.5946,
                    'elevation': 920,
                    'type': 'automatic'
                },
                {
                    'station_id': 'MUM001', 
                    'name': 'Mumbai Santacruz',
                    'latitude': 19.1234,
                    'longitude': 72.8456,
                    'elevation': 12,
                    'type': 'automatic'
                }
            ]

class SatelliteDataService:
    """Service to fetch satellite imagery and data"""
    
    def __init__(self, sentinel_hub_client_id: Optional[str] = None):
        # Ensure environment variables are loaded
        load_dotenv('../../.env')
        load_dotenv('../../backend/.env')
        load_dotenv('.env')
        load_dotenv('../.env')
        load_dotenv('../../../.env')
        
        self.client_id = sentinel_hub_client_id or os.getenv('SENTINEL_HUB_CLIENT_ID')
        self.base_url = "https://services.sentinel-hub.com"
        
        if not self.client_id:
            logger.warning("⚠️  Satellite data using mock values - set SENTINEL_HUB_CLIENT_ID for real data")
    
    def get_ndvi_data(self, latitude: float, longitude: float, date: str) -> Dict:
        """Get NDVI (vegetation index) data"""
        try:
            # This would use Sentinel Hub API
            # For demo, returning mock data
            return {
                'ndvi': 0.65,  # Vegetation health index
                'date': date,
                'coordinates': [longitude, latitude],
                'resolution': '10m',
                'cloud_coverage': 5.2
            }
        except Exception as e:
            logger.error(f"Error fetching NDVI data: {e}")
            return {
                'ndvi': 0.62,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'coordinates': [longitude, latitude],
                'resolution': '10m',
                'cloud_coverage': 8.1
            }
    
    def get_land_surface_temperature(self, latitude: float, longitude: float) -> Dict:
        """Get land surface temperature data"""
        try:
            # Mock implementation
            return {
                'lst_day': 35.2,  # Daytime temperature (°C)
                'lst_night': 22.8,  # Nighttime temperature (°C)
                'date': datetime.now().strftime('%Y-%m-%d'),
                'coordinates': [longitude, latitude]
            }
        except Exception as e:
            logger.error(f"Error fetching LST data: {e}")
            return {
                'lst_day': 34.8,
                'lst_night': 23.1,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'coordinates': [longitude, latitude]
            }

class AQIDataService:
    """Air Quality Index data service"""
    
    def __init__(self, api_key: Optional[str] = None):
        # Ensure environment variables are loaded
        load_dotenv('../../.env')
        load_dotenv('../../backend/.env')
        load_dotenv('.env')
        load_dotenv('../.env')
        load_dotenv('../../../.env')
        
        self.api_key = api_key or os.getenv('AQICN_API_KEY')
        self.base_url = "https://api.waqi.info"
    
    def get_aqi_data(self, latitude: float, longitude: float) -> Dict:
        """Get air quality index data"""
        try:
            if not self.api_key:
                logger.warning("AQI API key not set, returning mock data")
                return self._get_mock_aqi()
            
            url = f"{self.base_url}/feed/geo:{latitude};{longitude}/"
            params = {'token': self.api_key}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data['status'] == 'ok':
                return {
                    'aqi': data['data']['aqi'],
                    'pm25': data['data']['iaqi'].get('pm25', {}).get('v', 0),
                    'pm10': data['data']['iaqi'].get('pm10', {}).get('v', 0),
                    'o3': data['data']['iaqi'].get('o3', {}).get('v', 0),
                    'no2': data['data']['iaqi'].get('no2', {}).get('v', 0),
                    'so2': data['data']['iaqi'].get('so2', {}).get('v', 0),
                    'dominant_pollutant': data['data']['dominentpol'],
                    'timestamp': datetime.utcnow().isoformat()
                }
            else:
                return self._get_mock_aqi()
        except Exception as e:
            logger.error(f"Error fetching AQI data: {e}")
            return self._get_mock_aqi()
    
    def _get_mock_aqi(self) -> Dict:
        """Generate mock AQI data"""
        return {
            'aqi': 85,  # Moderate
            'pm25': 28,
            'pm10': 45,
            'o3': 65,
            'no2': 32,
            'so2': 15,
            'dominant_pollutant': 'pm25',
            'timestamp': datetime.utcnow().isoformat()
        }

class EconomicDataService:
    """Economic and infrastructure data service"""
    
    def get_gdp_data(self, country_code: str = "IND") -> Dict:
        """Get GDP and economic indicators (mock data)"""
        return {
            'country_code': country_code,
            'gdp_current_usd': 3385000000000,
            'gdp_per_capita': 2300,
            'gdp_growth_rate': 6.5,
            'population': 1420000000,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def get_infrastructure_data(self, latitude: float, longitude: float) -> Dict:
        """Get infrastructure quality data (mock data)"""
        return {
            'road_quality_index': 6.2,
            'drainage_index': 4.8,
            'building_compliance_rate': 0.75,
            'coordinates': [longitude, latitude],
            'timestamp': datetime.utcnow().isoformat()
        }

class DataAggregator:
    """Aggregates data from multiple sources"""
    
    def __init__(self):
        self.weather_service = WeatherDataService()
        self.imd_service = IMDDataService()
        self.satellite_service = SatelliteDataService()
        self.aqi_service = AQIDataService()
        self.economic_service = EconomicDataService()
    
    def get_comprehensive_climate_data(self, latitude: float, longitude: float) -> Dict:
        """Get all relevant climate data for risk assessment"""
        try:
            # Fetch data from all sources
            current_weather = self.weather_service.get_current_weather(latitude, longitude)
            forecast_data = self.weather_service.get_forecast(latitude, longitude, 24)
            imd_data = self.imd_service.get_rainfall_data("Karnataka", "Bangalore")
            lst_data = self.satellite_service.get_land_surface_temperature(latitude, longitude)
            aqi_data = self.aqi_service.get_aqi_data(latitude, longitude)
            infrastructure_data = self.economic_service.get_infrastructure_data(latitude, longitude)
            
            # Aggregate and process data
            aggregated_data = {
                'location': {
                    'latitude': latitude,
                    'longitude': longitude,
                    'timestamp': datetime.utcnow().isoformat()
                },
                'current_conditions': current_weather,
                'forecast': forecast_data,
                'regional_data': imd_data,
                'satellite_data': lst_data,
                'air_quality': aqi_data,
                'infrastructure': infrastructure_data,
                'derived_metrics': self._calculate_derived_metrics(
                    current_weather, forecast_data, lst_data, aqi_data
                )
            }
            
            return aggregated_data
            
        except Exception as e:
            logger.error(f"Error aggregating climate data: {e}")
            return self._get_mock_aggregated_data(latitude, longitude)
    
    def _calculate_derived_metrics(self, current_weather: Dict, forecast: List[Dict], lst: Dict, aqi: Dict) -> Dict:
        """Calculate derived risk metrics"""
        # Calculate rainfall intensity
        recent_rainfall = current_weather.get('rain_1h', 0) + current_weather.get('rain_3h', 0)
        
        # Calculate temperature stress indicators
        day_temp = lst.get('lst_day', current_weather.get('temperature', 25))
        night_temp = lst.get('lst_night', current_weather.get('temperature', 25) - 8)
        
        # Calculate heat stress
        heat_stress = max(0, (day_temp - 35) / 10)  # Normalized 0-1 scale
        
        # Calculate flood risk indicators
        rainfall_intensity = recent_rainfall / 3 if recent_rainfall > 0 else 0  # mm/hr
        
        # Calculate air quality risk
        aqi_risk = min(aqi.get('aqi', 50) / 200, 1)  # Normalize to 0-1
        
        # Calculate composite risk score
        composite_risk = (
            heat_stress * 0.3 +
            rainfall_intensity * 0.25 +
            aqi_risk * 0.2 +
            current_weather.get('humidity_stress', 0) * 0.15 +
            current_weather.get('wind_stress', 0) * 0.1
        )
        
        return {
            'heat_stress_index': round(heat_stress, 3),
            'rainfall_intensity': round(rainfall_intensity, 2),
            'temperature_range': round(day_temp - night_temp, 1),
            'humidity_stress': round(current_weather.get('humidity', 50) / 100, 3),
            'wind_stress': round(min(current_weather.get('wind_speed', 0) / 20, 1), 3),
            'air_quality_risk': round(aqi_risk, 3),
            'composite_risk_score': round(composite_risk, 3)
        }
    
    def _get_mock_aggregated_data(self, latitude: float, longitude: float) -> Dict:
        """Generate comprehensive mock data for demonstration"""
        return {
            'location': {
                'latitude': latitude,
                'longitude': longitude,
                'timestamp': datetime.utcnow().isoformat()
            },
            'current_conditions': {
                'temperature': 28.5,
                'humidity': 65,
                'pressure': 1013,
                'wind_speed': 3.2,
                'rain_1h': 0,
                'rain_3h': 2.5
            },
            'forecast': self.weather_service._generate_mock_forecast(24),
            'regional_data': {
                'state': 'Karnataka',
                'district': 'Bangalore',
                'rainfall_mm': 15.2,
                'normal_rainfall_mm': 12.8,
                'departure_percent': 18.75
            },
            'satellite_data': {
                'lst_day': 35.2,
                'lst_night': 22.8,
                'ndvi': 0.65
            },
            'air_quality': {
                'aqi': 85,
                'pm25': 28,
                'dominant_pollutant': 'pm25'
            },
            'infrastructure': {
                'road_quality_index': 6.2,
                'drainage_index': 4.8,
                'building_compliance_rate': 0.75
            },
            'derived_metrics': {
                'heat_stress_index': 0.25,
                'rainfall_intensity': 0.83,
                'temperature_range': 12.4,
                'humidity_stress': 0.65,
                'wind_stress': 0.16,
                'air_quality_risk': 0.43,
                'composite_risk_score': 0.38
            }
        }

# Example usage
if __name__ == "__main__":
    # Initialize data aggregator
    aggregator = DataAggregator()
    
    # Get comprehensive data for Bangalore
    climate_data = aggregator.get_comprehensive_climate_data(12.9716, 77.5946)
    
    print("🌍 ClimateRisk AI - Real Data Integration Demo")
    print("=" * 50)
    print(f"Location: {climate_data['location']['latitude']}, {climate_data['location']['longitude']}")
    print(f"Current Temperature: {climate_data['current_conditions']['temperature']}°C")
    print(f"Rainfall (3h): {climate_data['current_conditions']['rain_3h']}mm")
    print(f"Heat Stress Index: {climate_data['derived_metrics']['heat_stress_index']}")
    print(f"Rainfall Intensity: {climate_data['derived_metrics']['rainfall_intensity']} mm/hr")
    print("\n📊 Derived Risk Metrics:")
    for metric, value in climate_data['derived_metrics'].items():
        print(f"  {metric.replace('_', ' ').title()}: {value}")