"""
ClimateRisk AI Demo Script
Demonstrates core functionality without requiring database setup
"""

import json
from datetime import datetime
from uuid import uuid4

# Mock services for demonstration
class MockDatabase:
    def __init__(self):
        self.locations = {}
        self.risk_assessments = {}
    
    def add_location(self, location_data):
        location_id = str(uuid4())
        location_data['id'] = location_id
        location_data['created_at'] = datetime.utcnow().isoformat()
        self.locations[location_id] = location_data
        return location_data
    
    def get_location(self, location_id):
        return self.locations.get(location_id)
    
    def get_locations_near(self, latitude, longitude, radius_km=1.0):
        # Simple mock implementation - return all locations
        return list(self.locations.values())[:5]
    
    def add_flood_assessment(self, assessment_data):
        assessment_id = str(uuid4())
        assessment_data['id'] = assessment_id
        assessment_data['assessment_date'] = datetime.utcnow().isoformat()
        self.risk_assessments[assessment_id] = assessment_data
        return assessment_data

# Mock flood risk model
class MockFloodRiskModel:
    def predict_risk(self, features):
        # Simple rule-based prediction for demo
        risk_factors = [
            features.get('rainfall_intensity', 0) / 100,  # Normalize to 0-1
            (1 - features.get('drainage_efficiency', 0.5)),  # Inverse relationship
            features.get('terrain_slope', 2) / 45,  # Normalize slope
            (5 - features.get('soil_permeability', 2)) / 5,  # Lower permeability = higher risk
            abs(features.get('elevation_difference', 1)) / 10  # Higher elevation difference
        ]
        
        # Calculate weighted average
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
        
        return {
            'risk_score': round(risk_score, 3),
            'risk_level': risk_level,
            'confidence_score': 0.85,
            'model_version': 'demo-1.0.0',
            'features_used': features
        }

# Demo functions
def demo_location_creation(db):
    """Demo creating locations"""
    print("🏢 Creating Sample Locations...")
    
    locations = [
        {
            "name": "Bangalore Palace Area",
            "address": "Vasanth Nagar",
            "city": "Bangalore",
            "state": "Karnataka",
            "latitude": 12.9983,
            "longitude": 77.5946,
            "elevation": 920.0
        },
        {
            "name": "MG Road Commercial District",
            "address": "MG Road",
            "city": "Bangalore",
            "state": "Karnataka", 
            "latitude": 12.9762,
            "longitude": 77.5946,
            "elevation": 910.0
        },
        {
            "name": "Electronic City IT Hub",
            "address": "Electronic City",
            "city": "Bangalore",
            "state": "Karnataka",
            "latitude": 12.8391,
            "longitude": 77.6776,
            "elevation": 890.0
        }
    ]
    
    created_locations = []
    for location in locations:
        created = db.add_location(location)
        created_locations.append(created)
        print(f"  ✅ Created: {created['name']} ({created['latitude']}, {created['longitude']})")
    
    return created_locations

def demo_flood_risk_assessment(db, model, location_id):
    """Demo flood risk assessment"""
    print(f"\n🌧️  Assessing Flood Risk for Location: {location_id}")
    
    # Get location data
    location = db.get_location(location_id)
    if not location:
        print("  ❌ Location not found")
        return None
    
    # Simulate environmental data collection
    print(f"  📊 Collecting environmental data for {location['name']}...")
    
    # Example features (would come from various data sources)
    features = {
        'rainfall_intensity': 25.0,  # mm/hr
        'drainage_efficiency': 0.4,  # 0-1 scale (low efficiency)
        'terrain_slope': 1.2,  # degrees
        'soil_permeability': 1.5,  # cm/hr
        'elevation_difference': 0.8,  # meters from surrounding areas
        'land_use_intensity': 0.7,  # 0-1 scale
        'distance_to_water': 300.0,  # meters
        'population_density': 8000.0,  # people/sqkm
        'building_density': 0.6,  # 0-1 scale
        'historical_flood_frequency': 0.15  # 0-1 scale
    }
    
    # Show feature values
    print("  🔍 Environmental factors:")
    for key, value in features.items():
        print(f"    - {key.replace('_', ' ').title()}: {value}")
    
    # Get prediction
    print("\n  🧠 Analyzing flood risk...")
    prediction = model.predict_risk(features)
    
    # Create assessment record
    assessment_data = {
        'location_id': location_id,
        'risk_score': prediction['risk_score'],
        'risk_level': prediction['risk_level'],
        'rainfall_intensity': features['rainfall_intensity'],
        'drainage_efficiency': features['drainage_efficiency'],
        'terrain_slope': features['terrain_slope'],
        'soil_permeability': features['soil_permeability'],
        'elevation_difference': features['elevation_difference'],
        'confidence_score': prediction['confidence_score'],
        'model_version': prediction['model_version'],
        'features_used': features
    }
    
    # Save assessment
    assessment = db.add_flood_assessment(assessment_data)
    
    # Display results
    print(f"\n  📈 Flood Risk Assessment Results:")
    print(f"    Risk Score: {prediction['risk_score']:.3f} (0-1 scale)")
    print(f"    Risk Level: {prediction['risk_level'].upper()}")
    print(f"    Confidence: {prediction['confidence_score']:.2f}")
    print(f"    Key Risk Factors:")
    print(f"      - Rainfall Intensity: {features['rainfall_intensity']} mm/hr")
    print(f"      - Drainage Efficiency: {features['drainage_efficiency']:.0%}")
    print(f"      - Terrain Slope: {features['terrain_slope']}°")
    print(f"    Recommendations: {get_recommendation(prediction['risk_level'])}")
    
    return assessment

def get_recommendation(risk_level):
    """Get risk-based recommendations"""
    recommendations = {
        'low': "Low risk - Standard due diligence sufficient",
        'medium': "Moderate risk - Enhanced risk management advised",
        'high': "High risk - Comprehensive risk mitigation required", 
        'critical': "Critical risk - Significant investment in adaptation measures needed"
    }
    return recommendations.get(risk_level, "Risk assessment inconclusive")

def demo_risk_querying(db, location_id):
    """Demo querying existing risk data"""
    print(f"\n🔍 Querying Risk Data for Location: {location_id}")
    
    # Get location
    location = db.get_location(location_id)
    if not location:
        print("  ❌ Location not found")
        return
    
    print(f"  📍 Location: {location['name']}")
    print(f"  🌍 Coordinates: {location['latitude']}, {location['longitude']}")
    print(f"  🏙️  City: {location['city']}, {location['state']}")
    
    # Get nearby locations (demonstrates proximity search)
    print(f"\n  🔎 Finding nearby locations (within 2km):")
    nearby = db.get_locations_near(
        location['latitude'], 
        location['longitude'], 
        radius_km=2.0
    )
    
    for nearby_loc in nearby[:3]:  # Show first 3
        if nearby_loc['id'] != location_id:
            print(f"    - {nearby_loc['name']}")
    
    # Check for existing assessments
    assessments = [a for a in db.risk_assessments.values() 
                  if a['location_id'] == location_id]
    
    if assessments:
        latest = max(assessments, key=lambda x: x['assessment_date'])
        print(f"\n  📊 Latest Risk Assessment:")
        print(f"    Risk Level: {latest['risk_level'].upper()}")
        print(f"    Score: {latest['risk_score']:.3f}")
        print(f"    Assessment Date: {latest['assessment_date'][:10]}")

def main():
    """Main demo function"""
    print("🚀 ClimateRisk AI Demo - Risk Assessment System")
    print("=" * 60)
    print("Demonstrating hyperlocal climate risk intelligence platform\n")
    
    # Initialize services
    db = MockDatabase()
    model = MockFloodRiskModel()
    
    # Step 1: Create sample locations
    locations = demo_location_creation(db)
    print()
    
    # Step 2: Perform flood risk assessment on first location
    if locations:
        location_id = locations[0]['id']
        assessment = demo_flood_risk_assessment(db, model, location_id)
    
    # Step 3: Query existing risk data
    demo_risk_querying(db, location_id)
    
    # Step 4: Show system capabilities
    print(f"\n📊 System Summary:")
    print(f"  Locations in database: {len(db.locations)}")
    print(f"  Risk assessments completed: {len(db.risk_assessments)}")
    print(f"  Model version: demo-1.0.0")
    print(f"  Data sources: Weather, terrain, drainage, land use")
    
    print(f"\n✅ Demo completed successfully!")
    print(f"\n🔧 Next steps:")
    print(f"  1. Set up PostgreSQL with PostGIS for production")
    print(f"  2. Add real environmental data sources")
    print(f"  3. Train production ML models")
    print(f"  4. Implement authentication and security")
    print(f"  5. Add heat risk and CVI models")
    print(f"  6. Build enterprise dashboard")

if __name__ == "__main__":
    main()