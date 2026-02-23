"""
ClimateRisk AI - Advanced Flood Risk Engine
Hyperlocal flood probability prediction using ML and hydrological modeling
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, List, Tuple, Optional
import math

# ML Libraries
try:
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_squared_error, r2_score
    from sklearn.preprocessing import StandardScaler
    import xgboost as xgb
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("⚠️  ML libraries not available - using rule-based models")

logger = logging.getLogger(__name__)

class FloodRiskEngine:
    """
    Advanced Flood Risk Prediction Engine
    Combines hydrological modeling with ML for street-level predictions
    """
    
    def __init__(self):
        self.ml_models = {}
        self.scalers = {}
        self.historical_data = None
        self.is_trained = False
        self._initialize_base_models()
        
    def _initialize_base_models(self):
        """Initialize basic flood risk models"""
        if ML_AVAILABLE:
            try:
                # Initialize ML models
                self.ml_models['flood_probability'] = xgb.XGBRegressor(
                    n_estimators=100,
                    max_depth=6,
                    learning_rate=0.1,
                    random_state=42
                )
                
                self.ml_models['damage_estimation'] = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42
                )
                
                self.scalers['features'] = StandardScaler()
                self.scalers['target'] = StandardScaler()
                
                logger.info("✅ ML models initialized successfully")
            except Exception as e:
                logger.warning(f"ML initialization failed: {e}")
                self._setup_rule_based_models()
        else:
            self._setup_rule_based_models()
    
    def _setup_rule_based_models(self):
        """Setup fallback rule-based flood models"""
        logger.info("🔧 Setting up rule-based flood models")
        # Hydrological coefficients based on terrain and infrastructure
        self.hydro_coefficients = {
            'urban_drainage_efficiency': 0.7,
            'soil_absorption_rate': 0.3,
            'slope_factor': 0.8,
            'vegetation_factor': 0.9
        }
    
    def prepare_training_data(self, historical_flood_data: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare features and targets for ML training
        Features: elevation, slope, rainfall, drainage, soil_type, vegetation
        Target: flood_probability (0-100)
        """
        features = []
        targets = []
        
        for record in historical_flood_data:
            # Extract features
            feature_vector = [
                record.get('elevation', 100),  # meters above sea level
                record.get('slope', 2.0),      # degrees
                record.get('rainfall_24h', 0), # mm
                record.get('drainage_score', 50), # 0-100 scale
                record.get('soil_absorption', 0.5), # 0-1 scale
                record.get('vegetation_cover', 30), # percentage
                record.get('urban_density', 70),   # percentage
                record.get('distance_to_water', 500) # meters
            ]
            
            features.append(feature_vector)
            targets.append(record.get('flood_probability', 0))
        
        return np.array(features), np.array(targets)
    
    def train_models(self, historical_data: List[Dict]):
        """
        Train flood risk ML models
        """
        if not ML_AVAILABLE:
            logger.warning("ML not available - using rule-based approach")
            return False
        
        try:
            # Prepare data
            X, y = self.prepare_training_data(historical_data)
            
            if len(X) < 10:
                logger.warning("Insufficient training data - using rule-based models")
                return False
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scalers['features'].fit_transform(X_train)
            X_test_scaled = self.scalers['features'].transform(X_test)
            
            # Train flood probability model
            self.ml_models['flood_probability'].fit(X_train_scaled, y_train)
            
            # Train damage estimation model
            damage_features = np.column_stack([X_train_scaled, y_train])
            damage_targets = np.array([record.get('estimated_damage', 0) 
                                     for record in historical_data[:len(X_train)]])
            
            if len(damage_targets) > 0 and np.sum(damage_targets) > 0:
                self.ml_models['damage_estimation'].fit(damage_features, damage_targets)
            
            # Evaluate models
            train_pred = self.ml_models['flood_probability'].predict(X_train_scaled)
            test_pred = self.ml_models['flood_probability'].predict(X_test_scaled)
            
            train_r2 = r2_score(y_train, train_pred)
            test_r2 = r2_score(y_test, test_pred)
            
            logger.info(f"📊 Flood Model Training Results:")
            logger.info(f"   Training R²: {train_r2:.3f}")
            logger.info(f"   Testing R²: {test_r2:.3f}")
            
            self.is_trained = True
            return True
            
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            return False
    
    def predict_flood_risk(self, location_data: Dict) -> Dict:
        """
        Predict flood risk for specific location
        """
        try:
            # Extract location features
            features = np.array([[
                location_data.get('elevation', 100),
                location_data.get('slope', 2.0),
                location_data.get('current_rainfall', 0),
                location_data.get('drainage_score', 50),
                location_data.get('soil_absorption', 0.5),
                location_data.get('vegetation_cover', 30),
                location_data.get('urban_density', 70),
                location_data.get('distance_to_water', 500)
            ]])
            
            # Use ML model if available and trained
            if ML_AVAILABLE and self.is_trained:
                features_scaled = self.scalers['features'].transform(features)
                flood_probability = self.ml_models['flood_probability'].predict(features_scaled)[0]
                
                # Get damage estimation
                extended_features = np.column_stack([features_scaled, [flood_probability]])
                try:
                    estimated_damage = self.ml_models['damage_estimation'].predict(extended_features)[0]
                except:
                    estimated_damage = self._calculate_damage_estimate(flood_probability, location_data)
                
            else:
                # Use rule-based approach
                flood_probability = self._calculate_rule_based_risk(location_data)
                estimated_damage = self._calculate_damage_estimate(flood_probability, location_data)
            
            # Ensure probability is within bounds
            flood_probability = max(0, min(100, float(flood_probability)))
            
            # Categorize risk level
            risk_level = self._categorize_risk(flood_probability)
            
            return {
                'flood_probability': round(flood_probability, 2),
                'risk_level': risk_level,
                'estimated_damage': round(estimated_damage, 2),
                'confidence': self._calculate_confidence(location_data) if self.is_trained else 0.7,
                'risk_factors': self._identify_risk_factors(location_data),
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Flood risk prediction failed: {e}")
            return self._get_fallback_prediction()
    
    def _calculate_rule_based_risk(self, location_data: Dict) -> float:
        """
        Rule-based flood risk calculation using hydrological principles
        """
        # Base factors
        elevation_factor = max(0, min(1, (200 - location_data.get('elevation', 100)) / 200))
        slope_factor = max(0, min(1, location_data.get('slope', 2.0) / 10))
        rainfall_factor = min(1, location_data.get('current_rainfall', 0) / 100)
        
        # Infrastructure factors
        drainage_factor = location_data.get('drainage_score', 50) / 100
        urban_factor = location_data.get('urban_density', 70) / 100
        
        # Environmental factors
        soil_factor = location_data.get('soil_absorption', 0.5)
        vegetation_factor = (100 - location_data.get('vegetation_cover', 30)) / 100
        
        # Calculate composite risk (weighted average)
        risk_score = (
            elevation_factor * 0.25 +
            slope_factor * 0.15 +
            rainfall_factor * 0.25 +
            (1 - drainage_factor) * 0.20 +
            urban_factor * 0.10 +
            soil_factor * 0.03 +
            vegetation_factor * 0.02
        ) * 100
        
        return risk_score
    
    def _calculate_damage_estimate(self, flood_probability: float, location_data: Dict) -> float:
        """
        Estimate potential damage based on flood probability and property value
        """
        base_property_value = location_data.get('property_value', 5000000)  # Default ₹50 lakhs
        flood_depth = flood_probability * 0.03  # Simple depth estimation
        
        # Damage calculation based on flood depth
        if flood_depth < 0.1:
            damage_percentage = 0.05  # 5% for shallow flooding
        elif flood_depth < 0.5:
            damage_percentage = 0.25  # 25% for moderate flooding
        elif flood_depth < 1.0:
            damage_percentage = 0.60  # 60% for severe flooding
        else:
            damage_percentage = 0.90  # 90% for catastrophic flooding
        
        return base_property_value * damage_percentage * (flood_probability / 100)
    
    def _categorize_risk(self, probability: float) -> str:
        """Categorize flood risk level"""
        if probability < 20:
            return "LOW"
        elif probability < 50:
            return "MODERATE"
        elif probability < 80:
            return "HIGH"
        else:
            return "EXTREME"
    
    def _calculate_confidence(self, location_data: Dict) -> float:
        """Calculate prediction confidence based on data quality"""
        # Simple confidence based on available data points
        data_points = sum([
            1 if location_data.get('elevation') is not None else 0,
            1 if location_data.get('slope') is not None else 0,
            1 if location_data.get('current_rainfall') is not None else 0,
            1 if location_data.get('drainage_score') is not None else 0
        ])
        return min(1.0, data_points / 4)
    
    def _identify_risk_factors(self, location_data: Dict) -> List[str]:
        """Identify key risk factors for the location"""
        factors = []
        
        if location_data.get('elevation', 100) < 50:
            factors.append("Low elevation - prone to water accumulation")
        
        if location_data.get('slope', 5) < 1:
            factors.append("Flat terrain - poor drainage")
        
        if location_data.get('drainage_score', 50) < 30:
            factors.append("Poor drainage infrastructure")
        
        if location_data.get('urban_density', 50) > 80:
            factors.append("High urban density - increased runoff")
        
        if location_data.get('current_rainfall', 0) > 50:
            factors.append("Heavy rainfall event in progress")
        
        return factors if factors else ["Standard risk profile"]
    
    def _get_fallback_prediction(self) -> Dict:
        """Fallback prediction when errors occur"""
        return {
            'flood_probability': 25.0,
            'risk_level': 'MODERATE',
            'estimated_damage': 125000.0,
            'confidence': 0.5,
            'risk_factors': ['Using default risk assessment'],
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def generate_risk_heatmap(self, locations: List[Dict]) -> Dict:
        """
        Generate flood risk heatmap for multiple locations
        """
        results = []
        for location in locations:
            risk_data = self.predict_flood_risk(location)
            results.append({
                'latitude': location['latitude'],
                'longitude': location['longitude'],
                'flood_probability': risk_data['flood_probability'],
                'risk_level': risk_data['risk_level'],
                'estimated_damage': risk_data['estimated_damage']
            })
        
        return {
            'heatmap_data': results,
            'generated_at': datetime.utcnow().isoformat(),
            'total_locations': len(results)
        }
    
    def simulate_future_scenarios(self, location_data: Dict, years_ahead: int = 5) -> Dict:
        """
        Simulate flood risk under future climate scenarios
        """
        current_risk = self.predict_flood_risk(location_data)
        
        # Project risk increase based on climate trends
        annual_risk_increase = 0.03  # 3% annual increase
        projected_risk = current_risk['flood_probability'] * (1 + annual_risk_increase) ** years_ahead
        
        return {
            'current_risk': current_risk,
            'projected_risk': {
                'probability': min(100, projected_risk),
                'risk_level': self._categorize_risk(projected_risk),
                'year_projection': years_ahead,
                'annual_increase_rate': annual_risk_increase
            },
            'recommendations': self._generate_adaptation_recommendations(projected_risk)
        }
    
    def _generate_adaptation_recommendations(self, projected_risk: float) -> List[str]:
        """Generate recommendations based on projected risk"""
        recommendations = []
        
        if projected_risk > 70:
            recommendations.extend([
                "Install flood barriers and drainage improvements",
                "Consider property elevation or relocation",
                "Review flood insurance coverage",
                "Implement early warning systems"
            ])
        elif projected_risk > 40:
            recommendations.extend([
                "Improve local drainage infrastructure",
                "Plant vegetation for better water absorption",
                "Regular maintenance of drainage systems",
                "Community flood preparedness planning"
            ])
        else:
            recommendations.extend([
                "Monitor weather patterns regularly",
                "Maintain existing drainage systems",
                "Stay informed about local flood risks"
            ])
        
        return recommendations

# Example usage and testing
if __name__ == "__main__":
    # Initialize flood risk engine
    engine = FloodRiskEngine()
    
    # Sample location data for testing
    test_location = {
        'latitude': 12.9716,
        'longitude': 77.5946,
        'elevation': 920,  # meters (Bangalore)
        'slope': 2.5,      # degrees
        'current_rainfall': 75,  # mm (current rainfall)
        'drainage_score': 45,    # 0-100 scale
        'soil_absorption': 0.4,  # 0-1 scale
        'vegetation_cover': 25,  # percentage
        'urban_density': 85,     # percentage
        'distance_to_water': 800, # meters
        'property_value': 7500000  # ₹75 lakhs
    }
    
    # Test flood risk prediction
    result = engine.predict_flood_risk(test_location)
    
    print("🌊 ClimateRisk AI - Flood Risk Engine Demo")
    print("=" * 50)
    print(f"Flood Probability: {result['flood_probability']}%")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Estimated Damage: ₹{result['estimated_damage']:,.2f}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Risk Factors: {', '.join(result['risk_factors'])}")
    print()
    
    # Test future scenario simulation
    future_scenario = engine.simulate_future_scenarios(test_location, years_ahead=10)
    print("🔮 10-Year Flood Risk Projection:")
    print(f"Current Risk: {future_scenario['current_risk']['flood_probability']}%")
    print(f"Projected Risk: {future_scenario['projected_risk']['probability']:.1f}%")
    print(f"Recommendations: {len(future_scenario['recommendations'])} action items")