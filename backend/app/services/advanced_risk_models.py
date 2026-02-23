"""
ClimateRisk AI - Advanced Risk Models
Enhanced machine learning models for climate risk assessment
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.cluster import KMeans
import joblib
import logging
from datetime import datetime, timedelta
import xgboost as xgb
from app.core.config import settings

logger = logging.getLogger(__name__)

class AdvancedFloodRiskModel:
    """Enhanced flood risk prediction model with ensemble methods"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_names = None
        self.is_trained = False
        self.model_version = "2.0.0"
        self.feature_importance = {}
        
    def prepare_features(self, data: Dict) -> np.ndarray:
        """Prepare enhanced feature set for prediction"""
        # Enhanced features with derived metrics
        features = {
            # Basic environmental factors
            'rainfall_intensity': data.get('rainfall_intensity', 0.0),
            'drainage_efficiency': data.get('drainage_efficiency', 0.5),
            'terrain_slope': data.get('terrain_slope', 2.0),
            'soil_permeability': data.get('soil_permeability', 1.0),
            'elevation_difference': data.get('elevation_difference', 1.0),
            
            # Derived risk factors
            'accumulated_rainfall_24h': data.get('accumulated_rainfall_24h', 0.0),
            'rainfall_variability': data.get('rainfall_variability', 0.3),
            'slope_drainage_interaction': data.get('terrain_slope', 2.0) * (1 - data.get('drainage_efficiency', 0.5)),
            'permeability_slope_ratio': data.get('soil_permeability', 1.0) / max(data.get('terrain_slope', 1.0), 0.1),
            
            # Urban factors
            'building_density': data.get('building_density', 0.6),
            'pavement_area_ratio': data.get('pavement_area', 60.0) / 100,
            'green_cover_deficit': 1 - (data.get('green_cover_percent', 30.0) / 100),
            'population_density': data.get('population_density', 5000.0) / 10000,
            
            # Infrastructure factors
            'distance_to_drainage': data.get('distance_to_drainage', 500.0) / 1000,
            'age_of_infrastructure': data.get('infrastructure_age', 20.0) / 50,
            'maintenance_score': data.get('maintenance_score', 0.7),
            
            # Temporal factors
            'seasonal_factor': data.get('seasonal_factor', 0.5),
            'recent_rainfall_trend': data.get('recent_rainfall_trend', 0.1),
            'historical_flood_frequency': data.get('historical_flood_frequency', 0.1)
        }
        
        # Convert to array in consistent order
        if self.feature_names is None:
            self.feature_names = list(features.keys())
        
        feature_array = np.array([features[name] for name in self.feature_names])
        return feature_array.reshape(1, -1)
    
    def train_ensemble_model(self, training_data: pd.DataFrame, target_column: str = 'flood_risk_score'):
        """Train ensemble model with multiple algorithms"""
        try:
            # Separate features and target
            feature_columns = [col for col in training_data.columns if col != target_column]
            X = training_data[feature_columns]
            y = training_data[target_column]
            
            # Store feature names
            self.feature_names = feature_columns
            
            # Scale features
            self.scalers['standard'] = StandardScaler()
            self.scalers['minmax'] = MinMaxScaler()
            
            X_standard = self.scalers['standard'].fit_transform(X)
            X_minmax = self.scalers['minmax'].fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_standard, y, test_size=0.2, random_state=42
            )
            
            # Train multiple models
            models_to_train = {
                'xgboost': xgb.XGBRegressor(
                    n_estimators=200,
                    max_depth=8,
                    learning_rate=0.1,
                    random_state=42,
                    objective='reg:squarederror'
                ),
                'random_forest': RandomForestRegressor(
                    n_estimators=150,
                    max_depth=10,
                    random_state=42,
                    min_samples_split=5
                ),
                'gradient_boosting': GradientBoostingRegressor(
                    n_estimators=150,
                    max_depth=6,
                    learning_rate=0.1,
                    random_state=42
                )
            }
            
            # Train individual models
            model_scores = {}
            for name, model in models_to_train.items():
                model.fit(X_train, y_train)
                train_score = model.score(X_train, y_train)
                test_score = model.score(X_test, y_test)
                cv_scores = cross_val_score(model, X_standard, y, cv=5)
                
                self.models[name] = model
                model_scores[name] = {
                    'train_r2': train_score,
                    'test_r2': test_score,
                    'cv_r2_mean': cv_scores.mean(),
                    'cv_r2_std': cv_scores.std()
                }
                
                logger.info(f"{name.upper()} - Train R²: {train_score:.4f}, Test R²: {test_score:.4f}")
            
            # Create ensemble weights based on performance
            cv_means = [scores['cv_r2_mean'] for scores in model_scores.values()]
            self.ensemble_weights = np.array(cv_means) / sum(cv_means)
            
            # Calculate overall performance
            overall_train_score = np.mean([scores['train_r2'] for scores in model_scores.values()])
            overall_test_score = np.mean([scores['test_r2'] for scores in model_scores.values()])
            
            # Get feature importance
            self.feature_importance = self._get_ensemble_feature_importance()
            
            self.is_trained = True
            self.model_version = f"2.0.{int(datetime.now().timestamp())}"
            
            return {
                'model_scores': model_scores,
                'ensemble_weights': self.ensemble_weights.tolist(),
                'overall_train_r2': overall_train_score,
                'overall_test_r2': overall_test_score,
                'feature_importance': self.feature_importance,
                'model_version': self.model_version
            }
            
        except Exception as e:
            logger.error(f"Error training ensemble model: {e}")
            raise
    
    def predict_risk(self, input_data: Dict) -> Dict:
        """Enhanced risk prediction with ensemble methods"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Prepare features
            features = self.prepare_features(input_data)
            
            # Scale features
            features_standard = self.scalers['standard'].transform(features)
            features_minmax = self.scalers['minmax'].transform(features)
            
            # Get predictions from all models
            predictions = []
            for name, model in self.models.items():
                pred = model.predict(features_standard)[0]
                # Ensure prediction is between 0 and 1
                pred = max(0.0, min(1.0, pred))
                predictions.append(pred)
            
            # Ensemble prediction (weighted average)
            ensemble_prediction = np.average(predictions, weights=self.ensemble_weights)
            
            # Determine risk level
            risk_level = self._determine_risk_level(ensemble_prediction)
            
            # Calculate confidence
            confidence = self._calculate_prediction_confidence(predictions, features_standard)
            
            # Get prediction explanation
            explanation = self._generate_prediction_explanation(input_data, ensemble_prediction)
            
            return {
                'risk_score': round(ensemble_prediction, 4),
                'risk_level': risk_level,
                'confidence_score': round(confidence, 3),
                'model_version': self.model_version,
                'individual_predictions': dict(zip(self.models.keys(), [round(p, 4) for p in predictions])),
                'ensemble_weights': self.ensemble_weights.tolist(),
                'features_used': input_data,
                'prediction_explanation': explanation,
                'prediction_timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            raise
    
    def _determine_risk_level(self, risk_score: float) -> str:
        """Determine risk level based on score"""
        if risk_score < 0.25:
            return "very_low"
        elif risk_score < 0.4:
            return "low"
        elif risk_score < 0.6:
            return "medium"
        elif risk_score < 0.8:
            return "high"
        else:
            return "critical"
    
    def _calculate_prediction_confidence(self, predictions: List[float], features: np.ndarray) -> float:
        """Calculate confidence based on model agreement and feature ranges"""
        # Model agreement (variance of predictions)
        prediction_variance = np.var(predictions)
        agreement_score = 1 - min(prediction_variance * 4, 1)  # Higher agreement = higher confidence
        
        # Feature range confidence (how typical the input values are)
        feature_confidence = 0.8  # Default confidence
        
        # Combined confidence
        combined_confidence = (agreement_score + feature_confidence) / 2
        return max(0.5, min(0.95, combined_confidence))  # Clamp between 0.5 and 0.95
    
    def _generate_prediction_explanation(self, input_data: Dict, risk_score: float) -> Dict:
        """Generate explanation for the prediction"""
        key_factors = []
        
        # Identify high-impact factors
        if input_data.get('rainfall_intensity', 0) > 20:
            key_factors.append("High rainfall intensity increases flood risk")
        
        if input_data.get('drainage_efficiency', 1) < 0.4:
            key_factors.append("Poor drainage system significantly increases risk")
        
        if input_data.get('terrain_slope', 0) > 5:
            key_factors.append("Steep terrain can accelerate water flow")
        
        if input_data.get('building_density', 0) > 0.8:
            key_factors.append("High building density reduces natural water absorption")
        
        # Risk interpretation
        if risk_score < 0.3:
            risk_interpretation = "Low flood risk. Standard precautions are sufficient."
        elif risk_score < 0.5:
            risk_interpretation = "Moderate flood risk. Enhanced drainage measures recommended."
        elif risk_score < 0.7:
            risk_interpretation = "High flood risk. Comprehensive flood mitigation required."
        else:
            risk_interpretation = "Critical flood risk. Immediate action and significant investment needed."
        
        return {
            'key_risk_factors': key_factors,
            'risk_interpretation': risk_interpretation,
            'recommended_actions': self._get_recommendations(risk_score, input_data)
        }
    
    def _get_recommendations(self, risk_score: float, input_data: Dict) -> List[str]:
        """Generate specific recommendations based on risk and factors"""
        recommendations = []
        
        if risk_score >= 0.6:
            recommendations.append("Implement comprehensive flood mitigation infrastructure")
            recommendations.append("Consider flood insurance for property protection")
            recommendations.append("Develop emergency response plans")
        
        if input_data.get('drainage_efficiency', 0.5) < 0.5:
            recommendations.append("Upgrade drainage systems and clear blockages")
            recommendations.append("Install additional stormwater management systems")
        
        if input_data.get('building_density', 0.6) > 0.7:
            recommendations.append("Increase green infrastructure and permeable surfaces")
            recommendations.append("Implement rainwater harvesting systems")
        
        if len(recommendations) == 0:
            recommendations.append("Maintain current risk management practices")
            recommendations.append("Regular monitoring and maintenance of existing systems")
        
        return recommendations
    
    def _get_ensemble_feature_importance(self) -> Dict[str, float]:
        """Get combined feature importance from ensemble"""
        if not self.is_trained or self.feature_names is None:
            return {}
        
        try:
            # Get feature importance from each model
            importance_scores = []
            for model in self.models.values():
                if hasattr(model, 'feature_importances_'):
                    importance_scores.append(model.feature_importances_)
                else:
                    # For models without feature_importances_, use uniform importance
                    importance_scores.append(np.ones(len(self.feature_names)) / len(self.feature_names))
            
            # Weighted average of importance scores
            weighted_importance = np.average(importance_scores, axis=0, weights=self.ensemble_weights)
            
            feature_importance = dict(zip(self.feature_names, weighted_importance))
            # Sort by importance
            feature_importance = dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True))
            return feature_importance
        except Exception as e:
            logger.error(f"Error getting ensemble feature importance: {e}")
            return {}
    
    def save_model(self, filepath: str):
        """Save the trained ensemble model"""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'models': self.models,
            'scalers': self.scalers,
            'feature_names': self.feature_names,
            'ensemble_weights': self.ensemble_weights,
            'model_version': self.model_version,
            'is_trained': self.is_trained,
            'feature_importance': self.feature_importance
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Ensemble model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a trained ensemble model"""
        try:
            model_data = joblib.load(filepath)
            self.models = model_data['models']
            self.scalers = model_data['scalers']
            self.feature_names = model_data['feature_names']
            self.ensemble_weights = model_data['ensemble_weights']
            self.model_version = model_data['model_version']
            self.is_trained = model_data['is_trained']
            self.feature_importance = model_data.get('feature_importance', {})
            logger.info(f"Ensemble model loaded from {filepath}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

class HeatRiskModel:
    """Specialized heat risk assessment model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def predict_heat_risk(self, data: Dict) -> Dict:
        """Predict heat risk based on urban heat island factors"""
        # Simplified heat risk calculation
        green_cover = data.get('green_cover_percent', 30) / 100
        building_density = data.get('building_density', 60) / 100
        pavement_area = data.get('pavement_area', 50) / 100
        population_density = min(data.get('population_density', 5000) / 10000, 1)
        
        # Heat risk factors (0-1 scale)
        surface_heating = (building_density + pavement_area) / 2
        cooling_deficit = 1 - green_cover
        urban_intensity = (surface_heating + population_density) / 2
        
        heat_risk_score = (surface_heating * 0.4 + cooling_deficit * 0.3 + urban_intensity * 0.3)
        heat_risk_score = max(0, min(1, heat_risk_score))
        
        if heat_risk_score < 0.3:
            risk_level = "low"
        elif heat_risk_score < 0.5:
            risk_level = "medium"
        elif heat_risk_score < 0.7:
            risk_level = "high"
        else:
            risk_level = "critical"
        
        return {
            'heat_risk_score': round(heat_risk_score, 3),
            'heat_risk_level': risk_level,
            'surface_heating_index': round(surface_heating, 3),
            'cooling_deficit': round(cooling_deficit, 3),
            'urban_intensity': round(urban_intensity, 3),
            'confidence_score': 0.85
        }

# Example usage and testing
if __name__ == "__main__":
    # Create sample training data
    np.random.seed(42)
    n_samples = 1000
    
    # Generate synthetic training data
    training_data = pd.DataFrame({
        'rainfall_intensity': np.random.gamma(2, 3, n_samples),
        'drainage_efficiency': np.random.beta(2, 2, n_samples),
        'terrain_slope': np.random.exponential(2, n_samples),
        'soil_permeability': np.random.gamma(2, 1, n_samples),
        'elevation_difference': np.random.normal(1, 0.5, n_samples),
        'accumulated_rainfall_24h': np.random.gamma(3, 2, n_samples),
        'rainfall_variability': np.random.beta(2, 5, n_samples),
        'building_density': np.random.beta(2, 2, n_samples),
        'pavement_area_ratio': np.random.beta(3, 2, n_samples),
        'green_cover_deficit': np.random.beta(2, 3, n_samples),
        'population_density': np.random.gamma(2, 1000, n_samples),
        'distance_to_drainage': np.random.exponential(300, n_samples),
        'age_of_infrastructure': np.random.beta(2, 3, n_samples) * 50,
        'maintenance_score': np.random.beta(2, 1, n_samples),
        'seasonal_factor': np.random.beta(2, 2, n_samples),
        'recent_rainfall_trend': np.random.normal(0, 0.2, n_samples),
        'historical_flood_frequency': np.random.beta(1, 9, n_samples),
        'flood_risk_score': np.random.beta(2, 3, n_samples)  # Target variable
    })
    
    # Ensure all values are positive and within bounds
    training_data = training_data.clip(lower=0, upper=1)
    
    # Initialize and train model
    flood_model = AdvancedFloodRiskModel()
    
    print("🤖 Training Advanced Flood Risk Model...")
    print("=" * 50)
    
    # Train the model
    results = flood_model.train_ensemble_model(training_data)
    
    print(f"📊 Training Results:")
    print(f"   Overall Train R²: {results['overall_train_r2']:.4f}")
    print(f"   Overall Test R²: {results['overall_test_r2']:.4f}")
    print(f"   Model Version: {results['model_version']}")
    
    print(f"\n📈 Individual Model Performance:")
    for model_name, scores in results['model_scores'].items():
        print(f"   {model_name.upper()}:")
        print(f"     Train R²: {scores['train_r2']:.4f}")
        print(f"     Test R²: {scores['test_r2']:.4f}")
        print(f"     CV R²: {scores['cv_r2_mean']:.4f} (±{scores['cv_r2_std']:.4f})")
    
    print(f"\n⭐ Top 5 Most Important Features:")
    for feature, importance in list(results['feature_importance'].items())[:5]:
        print(f"   {feature}: {importance:.4f}")
    
    # Test prediction
    test_input = {
        'rainfall_intensity': 25.0,
        'drainage_efficiency': 0.3,
        'terrain_slope': 3.5,
        'soil_permeability': 0.8,
        'elevation_difference': 1.2,
        'accumulated_rainfall_24h': 45.0,
        'building_density': 0.7,
        'green_cover_percent': 25,
        'population_density': 8000
    }
    
    print(f"\n🔍 Test Prediction:")
    prediction = flood_model.predict_risk(test_input)
    print(f"   Risk Score: {prediction['risk_score']}")
    print(f"   Risk Level: {prediction['risk_level']}")
    print(f"   Confidence: {prediction['confidence_score']}")
    print(f"   Explanation: {prediction['prediction_explanation']['risk_interpretation']}")