"""
Simple ClimateRisk AI API Server
No external dependencies required - uses only Python standard library
"""

import json
import uuid
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time

# In-memory storage (would be database in production)
locations_db = {}
risk_assessments_db = {}

class ClimateRiskHandler(BaseHTTPRequestHandler):
    def _send_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def do_OPTIONS(self):
        self._send_response({}, 200)
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/':
            self._send_response({
                "name": "ClimateRisk AI API",
                "version": "1.0.0",
                "description": "Hyperlocal climate risk intelligence platform",
                "endpoints": {
                    "GET /": "API information",
                    "GET /health": "Health check",
                    "POST /api/v1/risk/score": "Get risk score for location",
                    "POST /api/v1/locations/": "Create new location",
                    "GET /api/v1/locations/nearby/{lat}/{lng}": "Find nearby locations"
                }
            })
        
        elif path == '/health':
            self._send_response({
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "version": "1.0.0",
                "database_connected": True,
                "locations_count": len(locations_db),
                "assessments_count": len(risk_assessments_db)
            })
        
        elif path.startswith('/api/v1/locations/nearby/'):
            # Parse coordinates from path
            try:
                parts = path.split('/')
                if len(parts) >= 6:
                    lat = float(parts[4])
                    lng = float(parts[5])
                    
                    # Get query parameters
                    query_params = parse_qs(parsed_path.query)
                    radius_km = float(query_params.get('radius_km', ['1.0'])[0])
                    limit = int(query_params.get('limit', ['20'])[0])
                    
                    # Find nearby locations (simple distance calculation)
                    nearby = []
                    for loc_id, location in locations_db.items():
                        distance = self._calculate_distance(
                            lat, lng, 
                            location['latitude'], location['longitude']
                        )
                        if distance <= radius_km:
                            nearby.append({
                                **location,
                                'distance_km': round(distance, 2)
                            })
                    
                    # Sort by distance and limit results
                    nearby.sort(key=lambda x: x['distance_km'])
                    self._send_response(nearby[:limit])
                else:
                    self._send_response({"error": "Invalid path format"}, 400)
            except Exception as e:
                self._send_response({"error": str(e)}, 400)
        
        else:
            self._send_response({"error": "Endpoint not found"}, 404)
    
    def do_POST(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # Read request body
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
        except json.JSONDecodeError:
            self._send_response({"error": "Invalid JSON"}, 400)
            return
        
        if path == '/api/v1/locations/':
            # Create new location
            required_fields = ['name', 'city', 'state', 'latitude', 'longitude']
            for field in required_fields:
                if field not in data:
                    self._send_response({"error": f"Missing required field: {field}"}, 400)
                    return
            
            # Validate coordinates for India
            if not self._validate_india_coordinates(data['latitude'], data['longitude']):
                self._send_response({"error": "Coordinates must be within India"}, 400)
                return
            
            # Create location
            location_id = str(uuid.uuid4())
            location = {
                'id': location_id,
                'name': data['name'],
                'address': data.get('address'),
                'city': data['city'],
                'state': data['state'],
                'pincode': data.get('pincode'),
                'latitude': data['latitude'],
                'longitude': data['longitude'],
                'elevation': data.get('elevation'),
                'created_at': datetime.utcnow().isoformat()
            }
            
            locations_db[location_id] = location
            self._send_response(location, 201)
        
        elif path == '/api/v1/risk/score':
            # Get risk score for location
            required_fields = ['latitude', 'longitude']
            for field in required_fields:
                if field not in data:
                    self._send_response({"error": f"Missing required field: {field}"}, 400)
                    return
            
            # Validate coordinates
            if not self._validate_india_coordinates(data['latitude'], data['longitude']):
                self._send_response({"error": "Coordinates must be within India"}, 400)
                return
            
            # Find or create location
            location = self._find_or_create_location(data)
            
            # Calculate risk assessment
            risk_assessment = self._calculate_risk_assessment(location, data)
            
            # Store assessment
            risk_assessments_db[risk_assessment['id']] = risk_assessment
            
            # Return comprehensive response
            response = {
                'location': location,
                'flood_risk': risk_assessment,
                'heat_risk': self._calculate_heat_risk(location, data),
                'overall_risk_level': self._determine_overall_risk(risk_assessment['risk_score']),
                'recommendation': self._get_recommendation(risk_assessment['risk_level']),
                'last_updated': datetime.utcnow().isoformat()
            }
            
            self._send_response(response)
        
        else:
            self._send_response({"error": "Endpoint not found"}, 404)
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points in kilometers"""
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
    
    def _validate_india_coordinates(self, latitude, longitude):
        """Validate if coordinates are within India's bounds"""
        return (6.0 <= latitude <= 37.0 and 68.0 <= longitude <= 98.0)
    
    def _find_or_create_location(self, data):
        """Find existing location or create new one"""
        lat, lng = data['latitude'], data['longitude']
        
        # Check if location already exists (approximate match)
        for location in locations_db.values():
            if (abs(location['latitude'] - lat) < 0.001 and 
                abs(location['longitude'] - lng) < 0.001):
                return location
        
        # Create new location
        location_id = str(uuid.uuid4())
        location = {
            'id': location_id,
            'name': f"Assessment Point ({lat:.4f}, {lng:.4f})",
            'city': data.get('city', 'Unknown'),
            'state': data.get('state', 'Unknown'),
            'latitude': lat,
            'longitude': lng,
            'created_at': datetime.utcnow().isoformat()
        }
        locations_db[location_id] = location
        return location
    
    def _calculate_risk_assessment(self, location, data):
        """Calculate flood risk assessment"""
        # Simulate environmental data collection
        features = {
            'rainfall_intensity': data.get('rainfall_intensity', 25.0),
            'drainage_efficiency': data.get('drainage_efficiency', 0.4),
            'terrain_slope': data.get('terrain_slope', 1.2),
            'soil_permeability': data.get('soil_permeability', 1.5),
            'elevation_difference': data.get('elevation_difference', 0.8),
            'land_use_intensity': 0.7,
            'distance_to_water': 300.0,
            'population_density': 8000.0,
            'building_density': 0.6,
            'historical_flood_frequency': 0.15
        }
        
        # Calculate risk score using weighted factors
        risk_factors = [
            features['rainfall_intensity'] / 100,  # Normalize to 0-1
            (1 - features['drainage_efficiency']),  # Inverse relationship
            features['terrain_slope'] / 45,  # Normalize slope
            (5 - features['soil_permeability']) / 5,  # Lower permeability = higher risk
            abs(features['elevation_difference']) / 10  # Higher elevation difference
        ]
        
        risk_score = sum(risk_factors) / len(risk_factors)
        risk_score = min(1.0, max(0.0, risk_score))  # Clamp to 0-1
        
        # Determine risk level
        if risk_score < 0.3:
            risk_level = "low"
        elif risk_score < 0.6:
            risk_level = "medium"
        elif risk_score < 0.8:
            risk_level = "high"
        else:
            risk_level = "critical"
        
        assessment_id = str(uuid.uuid4())
        return {
            'id': assessment_id,
            'location_id': location['id'],
            'assessment_date': datetime.utcnow().isoformat(),
            'risk_score': round(risk_score, 3),
            'risk_level': risk_level,
            'rainfall_intensity': features['rainfall_intensity'],
            'drainage_efficiency': features['drainage_efficiency'],
            'terrain_slope': features['terrain_slope'],
            'soil_permeability': features['soil_permeability'],
            'confidence_score': 0.85,
            'model_version': 'simple-1.0.0',
            'features_used': features
        }
    
    def _calculate_heat_risk(self, location, data):
        """Calculate heat risk (simplified)"""
        heat_score = 0.65  # Mock value
        return {
            'heat_risk_score': heat_score,
            'heat_risk_level': 'medium' if heat_score < 0.7 else 'high',
            'confidence_score': 0.82,
            'model_version': 'simple-1.0.0'
        }
    
    def _determine_overall_risk(self, flood_score):
        """Determine overall risk level"""
        if flood_score < 0.3:
            return "low"
        elif flood_score < 0.6:
            return "medium"
        elif flood_score < 0.8:
            return "high"
        else:
            return "critical"
    
    def _get_recommendation(self, risk_level):
        """Get risk-based recommendations"""
        recommendations = {
            'low': "Low risk - Standard due diligence sufficient",
            'medium': "Moderate risk - Enhanced risk management advised",
            'high': "High risk - Comprehensive risk mitigation required",
            'critical': "Critical risk - Significant investment in adaptation measures needed"
        }
        return recommendations.get(risk_level, "Risk assessment inconclusive")

def run_server(port=8000):
    """Start the HTTP server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, ClimateRiskHandler)
    print(f"🚀 ClimateRisk AI API Server running on http://localhost:{port}")
    print(f"📋 API Documentation: http://localhost:{port}")
    print(f"🩺 Health Check: http://localhost:{port}/health")
    print("⚡ Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server shutting down...")
        httpd.server_close()
        print("✅ Server stopped")

if __name__ == "__main__":
    # Add some sample data for demonstration
    sample_locations = [
        {
            'id': '123e4567-e89b-12d3-a456-426614174000',
            'name': 'Bangalore Palace Area',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'latitude': 12.9983,
            'longitude': 77.5946,
            'created_at': datetime.utcnow().isoformat()
        },
        {
            'id': '123e4567-e89b-12d3-a456-426614174001',
            'name': 'MG Road',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'latitude': 12.9762,
            'longitude': 77.5946,
            'created_at': datetime.utcnow().isoformat()
        }
    ]
    
    for location in sample_locations:
        locations_db[location['id']] = location
    
    # Start the server
    run_server()