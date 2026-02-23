"""
Test script for data integration services
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.app.services.data_integration import DataAggregator
import json

def test_data_integration():
    print("🌍 Testing ClimateRisk AI Data Integration")
    print("=" * 50)
    
    # Initialize aggregator
    aggregator = DataAggregator()
    
    # Test with Bangalore coordinates
    latitude = 12.9716
    longitude = 77.5946
    
    print(f"📍 Location: Bangalore, India ({latitude}, {longitude})")
    print()
    
    # Get comprehensive data
    climate_data = aggregator.get_comprehensive_climate_data(latitude, longitude)
    
    # Display results
    print("🌡️  CURRENT CONDITIONS:")
    current = climate_data['current_conditions']
    print(f"  Temperature: {current['temperature']}°C")
    print(f"  Humidity: {current['humidity']}%")
    print(f"  Wind Speed: {current['wind_speed']} m/s")
    print(f"  Rainfall (3h): {current['rain_3h']}mm")
    print()
    
    print("📊 DERIVED RISK METRICS:")
    metrics = climate_data['derived_metrics']
    print(f"  Heat Stress Index: {metrics['heat_stress_index']}")
    print(f"  Rainfall Intensity: {metrics['rainfall_intensity']} mm/hr")
    print(f"  Air Quality Risk: {metrics['air_quality_risk']}")
    print(f"  Composite Risk Score: {metrics['composite_risk_score']}")
    print()
    
    print("🌤️  AIR QUALITY:")
    aqi = climate_data['air_quality']
    print(f"  AQI: {aqi['aqi']} ({'Moderate' if aqi['aqi'] <= 100 else 'Unhealthy'})")
    print(f"  PM2.5: {aqi['pm25']} μg/m³")
    print(f"  Dominant Pollutant: {aqi['dominant_pollutant']}")
    print()
    
    print("🏗️  INFRASTRUCTURE DATA:")
    infra = climate_data['infrastructure']
    print(f"  Road Quality Index: {infra['road_quality_index']}/10")
    print(f"  Drainage Index: {infra['drainage_index']}/10")
    print(f"  Building Compliance: {infra['building_compliance_rate']*100}%")
    print()
    
    print("🔮 24-HOUR FORECAST (Next few entries):")
    forecast = climate_data['forecast'][:3]  # Show first 3 entries
    for i, entry in enumerate(forecast):
        temp = entry['temperature']
        rain = entry['rain']
        desc = entry['description']
        print(f"  Hour {i*3}: {temp}°C, {rain}mm rain - {desc}")
    print()
    
    print("✅ Data integration test completed successfully!")
    print("💡 All services are working with mock data fallback")
    
    # Save to file for inspection
    with open('climate_data_sample.json', 'w') as f:
        json.dump(climate_data, f, indent=2)
    print("💾 Sample data saved to climate_data_sample.json")

if __name__ == "__main__":
    test_data_integration()