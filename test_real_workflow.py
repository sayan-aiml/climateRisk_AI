"""
Test script for real workflow components
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from backend.app.services.real_data_processing import RealFloodRiskModel, FeatureEngineeringPipeline
    print("✅ Imports successful")
    
    # Test feature extraction
    pipeline = FeatureEngineeringPipeline()
    features = pipeline.extract_features(12.9716, 77.5946)
    print("✅ Feature extraction working")
    print(f"   Elevation: {features['elevation']:.1f}m")
    print(f"   Slope: {features['slope']:.1f}°")
    print(f"   Rainfall: {features['rainfall_24h']:.1f}mm")
    
    # Test ML model
    model = RealFloodRiskModel()
    prediction = model.predict_flood_risk(12.9716, 77.5946)
    print("✅ ML model prediction working")
    print(f"   Risk Score: {prediction['flood_probability']:.1f}%")
    print(f"   Risk Level: {prediction['risk_level']}")
    print(f"   Confidence: {prediction['confidence']:.1%}")
    
    print("\n🎉 All real workflow components working correctly!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()