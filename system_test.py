"""
ClimateRisk AI - Complete System Test
Tests all the functionality we've built
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Health Check: {data['status']}")
        print(f"   Locations in DB: {data['locations_count']}")
        print(f"   Assessments in DB: {data['assessments_count']}")
        return True
    else:
        print(f"❌ Health Check Failed: {response.status_code}")
        return False

def test_api_root():
    """Test the API root endpoint"""
    print("\n🔍 Testing API Root...")
    response = requests.get(f"{BASE_URL}/")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ API Root: {data['name']} v{data['version']}")
        print("   Available endpoints:")
        for endpoint, description in data['endpoints'].items():
            print(f"     {endpoint}: {description}")
        return True
    else:
        print(f"❌ API Root Failed: {response.status_code}")
        return False

def test_location_creation():
    """Test creating a new location"""
    print("\n🏢 Testing Location Creation...")
    location_data = {
        "name": "Test Property - Whitefield",
        "address": "Whitefield, Bangalore",
        "city": "Bangalore",
        "state": "Karnataka",
        "pincode": "560066",
        "latitude": 12.9719,
        "longitude": 77.7499,
        "elevation": 920.0
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/locations/",
        json=location_data
    )
    
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Location Created: {data['name']}")
        print(f"   ID: {data['id']}")
        print(f"   Coordinates: {data['latitude']}, {data['longitude']}")
        return data['id']
    else:
        print(f"❌ Location Creation Failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None

def test_risk_assessment(location_id=None):
    """Test risk assessment"""
    print("\n🌧️  Testing Risk Assessment...")
    
    # Use provided location or create test data
    if location_id:
        # Get location details first
        print("   Using existing location for assessment")
        risk_data = {
            "latitude": 12.9719,
            "longitude": 77.7499
        }
    else:
        risk_data = {
            "latitude": 12.8391,  # Electronic City
            "longitude": 77.6776,
            "rainfall_intensity": 30.0,
            "drainage_efficiency": 0.3,
            "terrain_slope": 2.5,
            "soil_permeability": 1.0
        }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/risk/score",
        json=risk_data
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Risk Assessment Completed")
        print(f"   Location: {data['location']['name']}")
        print(f"   Flood Risk: {data['flood_risk']['risk_level'].upper()} ({data['flood_risk']['risk_score']})")
        print(f"   Heat Risk: {data['heat_risk']['heat_risk_level'].upper()} ({data['heat_risk']['heat_risk_score']})")
        print(f"   Overall Risk: {data['overall_risk_level'].upper()}")
        print(f"   Recommendation: {data['recommendation']}")
        return True
    else:
        print(f"❌ Risk Assessment Failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return False

def test_nearby_locations():
    """Test finding nearby locations"""
    print("\n📍 Testing Nearby Locations...")
    
    response = requests.get(
        f"{BASE_URL}/api/v1/locations/nearby/12.9716/77.5946?radius_km=5.0&limit=10"
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data)} nearby locations:")
        for location in data[:5]:  # Show first 5
            print(f"   - {location['name']} ({location['distance_km']} km away)")
        return True
    else:
        print(f"❌ Nearby Locations Failed: {response.status_code}")
        return False

def demonstrate_complete_workflow():
    """Demonstrate the complete workflow"""
    print("\n" + "="*60)
    print("🚀 ClimateRisk AI - Complete System Demonstration")
    print("="*60)
    
    # Wait for server to be ready
    print("⏳ Waiting for API server to be ready...")
    max_wait = 30
    wait_time = 0
    
    while wait_time < max_wait:
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=1)
            if response.status_code == 200:
                print("✅ API Server is ready!")
                break
        except:
            pass
        
        print(f"   Waiting... ({wait_time}s)")
        time.sleep(2)
        wait_time += 2
    else:
        print("❌ API Server did not become ready in time")
        return False
    
    # Run all tests
    tests = [
        test_health_check,
        test_api_root,
        test_location_creation,
        test_risk_assessment,
        test_nearby_locations
    ]
    
    results = []
    location_id = None
    
    for i, test in enumerate(tests):
        if test.__name__ == 'test_location_creation':
            location_id = test()
            results.append(location_id is not None)
        elif test.__name__ == 'test_risk_assessment':
            results.append(test(location_id))
        else:
            results.append(test())
        
        if i < len(tests) - 1:  # Don't sleep after last test
            time.sleep(1)
    
    # Summary
    print("\n" + "="*60)
    print("📊 System Test Results Summary:")
    passed = sum(results)
    total = len(results)
    print(f"   Tests Passed: {passed}/{total}")
    print(f"   Success Rate: {passed/total*100:.1f}%")
    
    if passed == total:
        print("🎉 All tests passed! The system is working correctly.")
        print("\n🔧 What you can do now:")
        print("   1. Visit http://localhost:8000 for API documentation")
        print("   2. Use the endpoints to assess climate risks")
        print("   3. Integrate with your applications")
        print("   4. Add real data sources and improve models")
        return True
    else:
        print("❌ Some tests failed. Check the error messages above.")
        return False

def show_sample_api_calls():
    """Show sample API usage"""
    print("\n" + "="*60)
    print("📋 Sample API Usage Examples:")
    print("="*60)
    
    examples = [
        {
            "name": "Get Health Status",
            "method": "GET",
            "url": "/health",
            "description": "Check if the API is running"
        },
        {
            "name": "Create Location",
            "method": "POST",
            "url": "/api/v1/locations/",
            "body": '{"name": "My Property", "city": "Bangalore", "state": "Karnataka", "latitude": 12.9716, "longitude": 77.5946}',
            "description": "Add a new location to the system"
        },
        {
            "name": "Get Risk Score",
            "method": "POST",
            "url": "/api/v1/risk/score",
            "body": '{"latitude": 12.9716, "longitude": 77.5946}',
            "description": "Get comprehensive risk assessment for coordinates"
        },
        {
            "name": "Find Nearby Locations",
            "method": "GET",
            "url": "/api/v1/locations/nearby/12.9716/77.5946?radius_km=2.0&limit=5",
            "description": "Find locations within specified radius"
        }
    ]
    
    for example in examples:
        print(f"\n{example['name']}:")
        print(f"  {example['method']} {BASE_URL}{example['url']}")
        if 'body' in example:
            print(f"  Body: {example['body']}")
        print(f"  Purpose: {example['description']}")

if __name__ == "__main__":
    # Run the complete demonstration
    success = demonstrate_complete_workflow()
    
    # Show API examples
    show_sample_api_calls()
    
    print(f"\n{'='*60}")
    if success:
        print("✅ ClimateRisk AI System is Ready for Use!")
    else:
        print("❌ System has issues that need to be addressed")
    print("="*60)