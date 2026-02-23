#!/usr/bin/env python3
"""
ClimateRisk AI API Test Script
"""

import requests
import json
import time
from uuid import uuid4

# API Configuration
BASE_URL = "http://localhost:8000"
API_TIMEOUT = 30

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health Check: {data['status']}")
            print(f"   Database: {'✅ Connected' if data['database_connected'] else '❌ Disconnected'}")
            print(f"   Redis: {'✅ Connected' if data['redis_connected'] else '❌ Disconnected'}")
            return True
        else:
            print(f"❌ Health Check Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health Check Error: {e}")
        return False

def test_api_root():
    """Test the API root endpoint"""
    print("\n🔍 Testing API Root...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Root: {data['message']}")
            return True
        else:
            print(f"❌ API Root Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API Root Error: {e}")
        return False

def test_location_creation():
    """Test location creation endpoint"""
    print("\n🔍 Testing Location Creation...")
    try:
        location_data = {
            "name": "Test Location",
            "city": "Bangalore",
            "state": "Karnataka",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "elevation": 920.0
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/locations/",
            json=location_data,
            timeout=API_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Location Created: {data['name']}")
            print(f"   ID: {data['id']}")
            return data['id']
        else:
            print(f"❌ Location Creation Failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Location Creation Error: {e}")
        return None

def test_risk_assessment(location_id):
    """Test risk assessment endpoint"""
    print("\n🔍 Testing Risk Assessment...")
    try:
        risk_data = {
            "location_id": location_id,
            "rainfall_intensity": 25.0,
            "drainage_efficiency": 0.6,
            "terrain_slope": 1.5,
            "soil_permeability": 2.0,
            "elevation_difference": 1.0,
            "land_use_type": "residential"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/risk/flood",
            json=risk_data,
            timeout=API_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Flood Risk Assessment Created")
            print(f"   Risk Score: {data['risk_score']}")
            print(f"   Risk Level: {data['risk_level']}")
            print(f"   Confidence: {data['confidence_score']}")
            return True
        else:
            print(f"❌ Risk Assessment Failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Risk Assessment Error: {e}")
        return False

def test_risk_score_query():
    """Test risk score query endpoint"""
    print("\n🔍 Testing Risk Score Query...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/risk/score",
            json={
                "latitude": 12.9716,
                "longitude": 77.5946,
                "radius_km": 1.0
            },
            timeout=API_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Risk Score Query Successful")
            print(f"   Location: {data['location']['name']}")
            print(f"   Overall Risk Level: {data['overall_risk_level']}")
            if data['flood_risk']:
                print(f"   Flood Risk: {data['flood_risk']['risk_level']}")
            if data['heat_risk']:
                print(f"   Heat Risk: {data['heat_risk']['heat_risk_level']}")
            return True
        else:
            print(f"❌ Risk Score Query Failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Risk Score Query Error: {e}")
        return False

def test_nearby_locations():
    """Test nearby locations endpoint"""
    print("\n🔍 Testing Nearby Locations...")
    try:
        response = requests.get(
            f"{BASE_URL}/api/v1/locations/nearby/12.9716/77.5946?radius_km=2.0&limit=5",
            timeout=API_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Nearby Locations Query Successful")
            print(f"   Found {len(data)} locations")
            for location in data[:3]:  # Show first 3
                print(f"   - {location['name']} ({location['city']})")
            return True
        else:
            print(f"❌ Nearby Locations Query Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Nearby Locations Error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 ClimateRisk AI API Test Suite")
    print("=" * 50)
    
    # Wait for API to be ready
    print("⏳ Waiting for API to be ready...")
    max_wait = 60
    wait_time = 0
    
    while wait_time < max_wait:
        if test_health_check():
            break
        print(f"   Waiting... ({wait_time}s)")
        time.sleep(5)
        wait_time += 5
    else:
        print("❌ API did not become ready in time")
        return False
    
    # Run all tests
    tests = [
        test_api_root,
        test_location_creation,
        test_nearby_locations,
        test_risk_score_query
    ]
    
    results = []
    location_id = None
    
    for test in tests:
        if test.__name__ == 'test_location_creation':
            location_id = test()
            results.append(location_id is not None)
        elif test.__name__ == 'test_risk_assessment' and location_id:
            results.append(test(location_id))
        else:
            results.append(test())
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    passed = sum(results)
    total = len(results)
    print(f"   Passed: {passed}/{total}")
    print(f"   Success Rate: {passed/total*100:.1f}%")
    
    if passed == total:
        print("✅ All tests passed!")
        return True
    else:
        print("❌ Some tests failed")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)