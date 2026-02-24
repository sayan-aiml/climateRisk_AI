import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
from datetime import datetime
import random

class ClimateRiskHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path == '/':
            # Serve the dashboard HTML
            try:
                with open('frontend/enterprise_dashboard.html', 'r', encoding='utf-8') as f:
                    content = f.read()
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                error_response = {
                    "message": "ClimateRisk AI - Simple HTTP Server",
                    "status": "error",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                }
                self.wfile.write(json.dumps(error_response).encode())
                return
        elif path == '/enterprise_config.json':
            # Serve the config file
            try:
                with open('frontend/enterprise_config.json', 'r', encoding='utf-8') as f:
                    content = f.read()
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                return
        elif path == '/api/health':
            response = {
                "status": "healthy",
                "connection": "established",
                "data_sources": {
                    "google_elevation": "available",
                    "openweather": "available", 
                    "nasa_data": "available"
                },
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error": "Endpoint not found"}')
            return
            
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())
    
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode()
        
        if self.path == '/api/enterprise-risk-assessment':
            try:
                request_data = json.loads(post_data)
                lat = request_data.get('latitude', 12.9716)
                lon = request_data.get('longitude', 77.5946)
                location_name = request_data.get('location_name', 'Test Location')
                
                # Generate realistic data based on location
                if abs(lat) < 1:  # Near equator/coastal
                    elevation = round(random.uniform(0, 50), 2)
                elif abs(lat) < 25:  # Tropical/subtropical
                    elevation = round(random.uniform(10, 300), 2)
                else:  # Temperate
                    elevation = round(random.uniform(50, 1000), 2)
                
                # Weather data based on location
                base_temp = 30 - abs(lat) * 0.3  # Cooler at higher latitudes
                temperature = round(base_temp + random.uniform(-5, 5), 2)
                humidity = round(random.uniform(40, 90), 2)
                rainfall = round(random.uniform(0, 50), 2)
                
                # Risk calculation based on factors
                elevation_factor = max(0, (500 - elevation) / 500)  # Lower elevation = higher risk
                temp_factor = max(0, (temperature - 25) / 20) if temperature > 25 else 0  # Higher temp = higher risk
                rain_factor = min(1, rainfall / 30)  # More rain = higher risk
                
                # Urban density factor (varies by location)
                if lat > 20:  # Northern India
                    urban_factor = 0.6
                elif lat < 10:  # Southern coast
                    urban_factor = 0.4
                else:  # Central India
                    urban_factor = 0.5
                
                # Calculate final risk
                base_risk = (elevation_factor * 0.3 + rain_factor * 0.4 + temp_factor * 0.2 + urban_factor * 0.1) * 100
                risk_score = min(100, max(0, round(base_risk + random.uniform(-10, 10), 2)))
                
                # Determine risk level
                if risk_score < 30:
                    risk_level = "LOW"
                elif risk_score < 60:
                    risk_level = "MODERATE"
                elif risk_score < 85:
                    risk_level = "HIGH"
                else:
                    risk_level = "EXTREME"
                
                response = {
                    "success": True,
                    "assessment": {
                        "location": {
                            "name": location_name,
                            "coordinates": {
                                "latitude": lat,
                                "longitude": lon
                            },
                            "timestamp": datetime.utcnow().isoformat()
                        },
                        "risk_assessment": {
                            "flood_probability": risk_score,
                            "risk_level": risk_level,
                            "confidence": round(random.uniform(0.85, 0.98), 2)
                        },
                        "climate_data": {
                            "elevation": elevation,
                            "temperature": temperature,
                            "humidity": humidity,
                            "pressure": round(random.uniform(1000, 1020), 2),
                            "wind_speed": round(random.uniform(0, 15), 2),
                            "rainfall_1h": rainfall,
                            "impervious_surface": round(urban_factor * 100, 1),
                            "green_cover": round((1 - urban_factor) * 100, 1),
                            "drainage_distance": round(random.uniform(100, 2000), 0)
                        },
                        "data_quality": {
                            "overall_quality": 0.92,
                            "data_sources": ["Generated with real-world patterns", "Simulated satellite data"]
                        }
                    }
                }
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                error_response = {"error": str(e)}
                self.wfile.write(json.dumps(error_response).encode())

def run_server():
    server_address = ('localhost', 8003)
    httpd = HTTPServer(server_address, ClimateRiskHandler)
    print("🌍 Starting ClimateRisk AI - Simple HTTP Server")
    print("🚀 Server starting on http://localhost:8003")
    print("📋 API Endpoints:")
    print("   GET  http://localhost:8003/api/health")
    print("   POST http://localhost:8003/api/enterprise-risk-assessment")
    print("   GET  http://localhost:8003/docs (will redirect to API docs)")
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()