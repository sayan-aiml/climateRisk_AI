import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import logging
from datetime import datetime
import xgboost as xgb
from app.core.config import settings

logger = logging.getLogger(__name__)

class FloodRiskModel:
    """Flood risk prediction model using ensemble methods"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.is_trained = False
        self.model_version = "1.0.0"
        
    def prepare_features(self, data: Dict) -> np.ndarray:
        """Prepare features for prediction"""
        # Required features with default values
        features = {
            'rainfall_intensity': data.get('rainfall_intensity', 0.0),  # mm/hr
            'drainage_efficiency': data.get('drainage_efficiency', 0.5),  # 0-1 scale
            'terrain_slope': data.get('terrain_slope', 2.0),  # degrees
            'soil_permeability': data.get('soil_permeability', 1.0),  # cm/hr
            'elevation_difference': data.get('elevation_difference', 1.0),  # meters
            'land_use_intensity': data.get('land_use_intensity', 0.7),  # 0-1 scale
            'distance_to_water': data.get('distance_to_water', 500.0),  # meters
            'population_density': data.get('population_density', 5000.0),  # people/sqkm
            'building_density': data.get('building_density', 0.6),  # 0-1 scale
            'historical_flood_frequency': data.get('historical_flood_frequency', 0.1)  # 0-1 scale
        }
        
        # Convert to array in consistent order
        feature_array = np.array([features[name] for name in self.feature_names or features.keys()])
        return feature_array.reshape(1, -1)
    
    def train_model(self, training_data: pd.DataFrame, target_column: str = 'flood_risk_score'):
        """Train the flood risk prediction model"""
        try:
            # Separate features and target
            feature_columns = [col for col in training_data.columns if col != target_column]
            X = training_data[feature_columns]
            y = training_data[target_column]
            
            # Store feature names
            self.feature_names = feature_columns
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42
            )
            
            # Train ensemble model
            # Use XGBoost for better performance
            self.model = xgb.XGBRegressor(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                objective='reg:squarederror'
            )
            
            self.model.fit(X_train, y_train)
            
            # Evaluate model
            train_score = self.model.score(X_train, y_train)
            test_score = self.model.score(X_test, y_test)
            
            # Cross-validation
            cv_scores = cross_val_score(self.model, X_scaled, y, cv=5)
            
            logger.info(f"Model trained successfully")
            logger.info(f"Training R²: {train_score:.4f}")
            logger.info(f"Testing R²: {test_score:.4f}")
            logger.info(f"Cross-validation R²: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
            
            self.is_trained = True
            self.model_version = f"1.0.{int(datetime.now().timestamp())}"
            
            return {
                'train_r2': train_score,
                'test_r2': test_score,
                'cv_r2_mean': cv_scores.mean(),
                'cv_r2_std': cv_scores.std(),
                'feature_importance': self.get_feature_importance()
            }
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            raise
    
    def predict_risk(self, input_data: Dict) -> Dict:
        """Predict flood risk for given input data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Prepare features
            features = self.prepare_features(input_data)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Make prediction
            risk_score = float(self.model.predict(features_scaled)[0])
            
            # Ensure score is between 0 and 1
            risk_score = max(0.0, min(1.0, risk_score))
            
            # Determine risk level
            if risk_score < 0.3:
                risk_level = "low"
            elif risk_score < 0.6:
                risk_level = "medium"
            elif risk_score < 0.8:
                risk_level = "high"
            else:
                risk_level = "critical"
            
            # Calculate confidence (based on model uncertainty)
            confidence = self._calculate_confidence(features_scaled)
            
            return {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'confidence_score': confidence,
                'model_version': self.model_version,
                'features_used': input_data,
                'prediction_timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            raise
    
    def _calculate_confidence(self, features: np.ndarray) -> float:
        """Calculate confidence score based on feature values and model uncertainty"""
        try:
            # Simple confidence calculation based on feature ranges
            # In production, this could use model uncertainty estimation techniques
            feature_ranges = {
                'rainfall_intensity': (0, 100),
                'drainage_efficiency': (0, 1),
                'terrain_slope': (0, 45),
                'soil_permeability': (0, 10),
                'elevation_difference': (-10, 100),
                'land_use_intensity': (0, 1),
                'distance_to_water': (0, 5000),
                'population_density': (0, 50000),
                'building_density': (0, 1),
                'historical_flood_frequency': (0, 1)
            }
            
            confidence_scores = []
            for i, (feature_name, feature_value) in enumerate(zip(self.feature_names, features[0])):
                if feature_name in feature_ranges:
                    min_val, max_val = feature_ranges[feature_name]
                    # Higher confidence when values are within expected ranges
                    if min_val <= feature_value <= max_val:
                        confidence_scores.append(1.0)
                    else:
                        # Lower confidence for extreme values
                        confidence_scores.append(0.5)
                else:
                    confidence_scores.append(0.8)  # Default confidence
            
            return float(np.mean(confidence_scores))
            
        except Exception as e:
            logger.warning(f"Error calculating confidence: {e}")
            return 0.7  # Default confidence
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from the trained model"""
        if not self.is_trained or self.feature_names is None:
            return {}
        
        try:
            importances = self.model.feature_importances_
            feature_importance = dict(zip(self.feature_names, importances))
            # Sort by importance
            feature_importance = dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True))
            return feature_importance
        except Exception as e:
            logger.error(f"Error getting feature importance: {e}")
            return {}
    
    def save_model(self, filepath: str):
        """Save the trained model to disk"""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'model_version': self.model_version,
            'is_trained': self.is_trained
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a trained model from disk"""
        try:
            model_data = joblib.load(filepath)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_names = model_data['feature_names']
            self.model_version = model_data['model_version']
            self.is_trained = model_data['is_trained']
            logger.info(f"Model loaded from {filepath}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def get_model_info(self) -> Dict:
        """Get model information and metadata"""
        return {
            'is_trained': self.is_trained,
            'model_version': self.model_version,
            'feature_names': self.feature_names,
            'feature_importance': self.get_feature_importance() if self.is_trained else None
        }