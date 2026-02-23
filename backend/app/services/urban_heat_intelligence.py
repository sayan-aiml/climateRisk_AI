"""
ClimateRisk AI - Urban Heat Intelligence Engine
Advanced urban heat island analysis and prediction
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Tuple, Optional
import math

# ML Libraries
try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("⚠️  ML libraries not available for heat analysis")

logger = logging.getLogger(__name__)

class UrbanHeatIntelligence:
    """
    Urban Heat Island Analysis and Prediction Engine
    Calculates surface temperature, heat risk scores, and mitigation strategies
    """
    
    def __init__(self):
        self.ml_model = None
        self.scaler = None
        self.is_trained = False
        self._initialize_models()
        
    def _initialize_models(self):
        """Initialize heat analysis models"""
        if ML_AVAILABLE:
            try:
                self.ml_model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=8,
                    random_state=42
                )
                self.scaler = StandardScaler()
                logger.info("✅ Heat intelligence models initialized")
            except Exception as e:
                logger.warning(f"Heat model initialization failed: {e}")
        else:
            logger.info("🔧 Using rule-based heat analysis")
    
    def calculate_surface_temperature(self, location_data: Dict) -> Dict:
        """
        Calculate surface temperature based on multiple factors
        """
        try:
            # Base temperature from weather API
            base_temp = location_data.get('air_temperature', 25.0)
            
            # Urban heat island effect calculation
            uhi_effect = self._calculate_uhi_effect(location_data)
            
            # Surface temperature = base + UHI effect + adjustments
            surface_temp = base_temp + uhi_effect
            
            # Apply time-of-day and seasonal adjustments
            surface_temp = self._apply_temporal_adjustments(surface_temp, location_data)
            
            # Calculate heat stress index
            heat_stress = self._calculate_heat_stress_index(surface_temp, 
                                                          location_data.get('humidity', 60))
            
            return {
                'surface_temperature': round(surface_temp, 2),
                'air_temperature': base_temp,
                'uhi_effect': round(uhi_effect, 2),
                'heat_stress_index': round(heat_stress, 3),
                'heat_risk_level': self._categorize_heat_risk(heat_stress),
                'confidence': 0.85,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Surface temperature calculation failed: {e}")
            return self._get_fallback_heat_data()
    
    def _calculate_uhi_effect(self, location_data: Dict) -> float:
        """
        Calculate Urban Heat Island effect based on urban characteristics
        """
        # Factors contributing to UHI
        concrete_exposure = location_data.get('concrete_cover', 70) / 100  # 0-1 scale
        vegetation_lack = (100 - location_data.get('vegetation_cover', 30)) / 100  # 0-1 scale
        building_density = location_data.get('building_density', 80) / 100  # 0-1 scale
        industrial_activity = location_data.get('industrial_activity', 0.3)  # 0-1 scale
        
        # Population density effect
        population_density = min(1.0, location_data.get('population_density', 5000) / 20000)
        
        # Calculate UHI effect (typically 1-10°C increase)
        uhi_effect = (
            concrete_exposure * 3.0 +
            vegetation_lack * 2.5 +
            building_density * 2.0 +
            industrial_activity * 1.5 +
            population_density * 1.0
        )
        
        return min(10.0, uhi_effect)  # Cap at 10°C maximum
    
    def _apply_temporal_adjustments(self, temperature: float, location_data: Dict) -> float:
        """
        Apply time-of-day and seasonal temperature adjustments
        """
        # Time of day adjustment (peak heat typically 2-4 PM)
        hour = datetime.now().hour
        if 10 <= hour <= 16:  # Daytime hours
            # Peak heat effect
            time_factor = 1.0 + 0.2 * math.sin((hour - 14) * math.pi / 12)
        else:
            # Nighttime cooling
            time_factor = 0.8 + 0.2 * math.cos((hour - 2) * math.pi / 12)
        
        # Seasonal adjustment (India - hottest months April-June)
        month = datetime.now().month
        if 4 <= month <= 6:  # Hot season
            seasonal_factor = 1.3
        elif 11 <= month <= 2:  # Cool season
            seasonal_factor = 0.8
        else:  # Monsoon/transition
            seasonal_factor = 1.0
        
        return temperature * time_factor * seasonal_factor
    
    def _calculate_heat_stress_index(self, temperature: float, humidity: float) -> float:
        """
        Calculate heat stress index using temperature and humidity
        Uses a simplified version of heat index calculation
        """
        # Simple heat stress calculation (0-1 scale)
        temp_factor = max(0, min(1, (temperature - 25) / 25))  # Normalize to 25-50°C range
        humidity_factor = humidity / 100  # 0-1 scale
        
        # Combined heat stress (weighted average)
        heat_stress = (
            temp_factor * 0.7 +  # Temperature is primary factor
            humidity_factor * 0.3   # Humidity amplifies heat effects
        )
        
        return min(1.0, heat_stress)
    
    def _categorize_heat_risk(self, heat_stress: float) -> str:
        """Categorize heat risk level"""
        if heat_stress < 0.3:
            return "LOW"
        elif heat_stress < 0.6:
            return "MODERATE"
        elif heat_stress < 0.8:
            return "HIGH"
        else:
            return "EXTREME"
    
    def analyze_heat_vulnerability(self, location_data: Dict) -> Dict:
        """
        Comprehensive heat vulnerability analysis
        """
        surface_data = self.calculate_surface_temperature(location_data)
        
        # Calculate additional vulnerability factors
        vulnerability_factors = self._calculate_vulnerability_factors(location_data)
        
        # Overall vulnerability score (0-100)
        vulnerability_score = self._calculate_vulnerability_score(
            surface_data['heat_stress_index'],
            vulnerability_factors
        )
        
        # Identify vulnerable populations
        vulnerable_populations = self._identify_vulnerable_populations(location_data)
        
        return {
            'surface_temperature': surface_data,
            'vulnerability_score': round(vulnerability_score, 2),
            'vulnerability_level': self._categorize_vulnerability(vulnerability_score),
            'vulnerability_factors': vulnerability_factors,
            'vulnerable_populations': vulnerable_populations,
            'mitigation_potential': self._calculate_mitigation_potential(location_data),
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def _calculate_vulnerability_factors(self, location_data: Dict) -> Dict:
        """
        Calculate various heat vulnerability factors
        """
        factors = {
            'population_sensitivity': self._calculate_population_sensitivity(location_data),
            'exposure_level': self._calculate_exposure_level(location_data),
            'adaptive_capacity': self._calculate_adaptive_capacity(location_data)
        }
        return factors
    
    def _calculate_population_sensitivity(self, location_data: Dict) -> float:
        """
        Calculate population sensitivity to heat
        """
        # Age distribution factors
        elderly_population = location_data.get('elderly_population', 15) / 100  # 65+ percentage
        young_children = location_data.get('young_children', 12) / 100  # 0-5 percentage
        
        # Health factors
        chronic_illness_rate = location_data.get('chronic_illness_rate', 20) / 100
        
        # Income factor (lower income = higher sensitivity)
        low_income_rate = location_data.get('low_income_rate', 30) / 100
        
        sensitivity = (
            elderly_population * 0.3 +
            young_children * 0.25 +
            chronic_illness_rate * 0.3 +
            low_income_rate * 0.15
        )
        
        return min(1.0, sensitivity)
    
    def _calculate_exposure_level(self, location_data: Dict) -> float:
        """
        Calculate population exposure to heat
        """
        # Time spent outdoors
        outdoor_work = location_data.get('outdoor_work_percentage', 25) / 100
        public_transport = location_data.get('public_transport_users', 40) / 100
        
        # Urban exposure
        urban_density = location_data.get('urban_density', 70) / 100
        concrete_cover = location_data.get('concrete_cover', 70) / 100
        
        exposure = (
            outdoor_work * 0.3 +
            public_transport * 0.2 +
            urban_density * 0.25 +
            concrete_cover * 0.25
        )
        
        return min(1.0, exposure)
    
    def _calculate_adaptive_capacity(self, location_data: Dict) -> float:
        """
        Calculate community's ability to adapt to heat
        """
        # Infrastructure factors
        ac_coverage = location_data.get('ac_coverage', 40) / 100  # Air conditioning
        cooling_centers = location_data.get('cooling_centers', 2)  # Number per sq km
        green_spaces = location_data.get('green_spaces_per_km2', 1.5)  # Parks/areas
        
        # Healthcare access
        healthcare_access = location_data.get('healthcare_access', 70) / 100
        
        # Economic capacity
        avg_income = location_data.get('avg_household_income', 500000)  # Annual INR
        economic_capacity = min(1.0, avg_income / 1000000)  # Normalize to 10 lakhs
        
        adaptive_capacity = (
            ac_coverage * 0.25 +
            min(1.0, cooling_centers / 5) * 0.2 +  # Normalize to 5 centers/km²
            min(1.0, green_spaces / 3) * 0.2 +     # Normalize to 3 spaces/km²
            healthcare_access * 0.2 +
            economic_capacity * 0.15
        )
        
        return min(1.0, adaptive_capacity)
    
    def _calculate_vulnerability_score(self, heat_stress: float, factors: Dict) -> float:
        """
        Calculate overall heat vulnerability score (0-100)
        """
        sensitivity = factors['population_sensitivity']
        exposure = factors['exposure_level']
        adaptive_capacity = factors['adaptive_capacity']
        
        # Vulnerability = (Sensitivity × Exposure) / Adaptive Capacity
        # Higher sensitivity and exposure increase vulnerability
        # Higher adaptive capacity decreases vulnerability
        raw_vulnerability = (sensitivity * exposure) / max(0.1, adaptive_capacity)
        
        # Scale to 0-100 and apply heat stress factor
        vulnerability_score = min(100, raw_vulnerability * 50 * (1 + heat_stress))
        
        return vulnerability_score
    
    def _categorize_vulnerability(self, score: float) -> str:
        """Categorize vulnerability level"""
        if score < 25:
            return "LOW"
        elif score < 50:
            return "MODERATE"
        elif score < 75:
            return "HIGH"
        else:
            return "EXTREME"
    
    def _identify_vulnerable_populations(self, location_data: Dict) -> List[str]:
        """
        Identify specific vulnerable population groups
        """
        vulnerable = []
        
        if location_data.get('elderly_population', 0) > 20:
            vulnerable.append("Elderly population (>20%)")
        
        if location_data.get('young_children', 0) > 15:
            vulnerable.append("Young children (>15%)")
        
        if location_data.get('low_income_rate', 0) > 40:
            vulnerable.append("Low-income households (>40%)")
        
        if location_data.get('chronic_illness_rate', 0) > 25:
            vulnerable.append("High chronic illness rates")
        
        if location_data.get('outdoor_work_percentage', 0) > 30:
            vulnerable.append("High outdoor work population")
        
        return vulnerable if vulnerable else ["General population - moderate risk"]
    
    def _calculate_mitigation_potential(self, location_data: Dict) -> Dict:
        """
        Calculate potential for heat mitigation strategies
        """
        return {
            'green_roof_potential': self._calculate_green_roof_potential(location_data),
            'shade_structure_potential': self._calculate_shade_potential(location_data),
            'cool_pavement_potential': self._calculate_cool_pavement_potential(location_data),
            'urban_forestry_potential': self._calculate_urban_forestry_potential(location_data),
            'water_feature_potential': self._calculate_water_feature_potential(location_data)
        }
    
    def _calculate_green_roof_potential(self, location_data: Dict) -> float:
        """Calculate potential for green roof installation"""
        building_density = location_data.get('building_density', 80)
        flat_roof_percentage = location_data.get('flat_roof_percentage', 60)
        return min(1.0, (building_density * flat_roof_percentage) / 8000)
    
    def _calculate_shade_potential(self, location_data: Dict) -> float:
        """Calculate potential for shade structures"""
        concrete_cover = location_data.get('concrete_cover', 70)
        public_spaces = location_data.get('public_spaces', 15)  # Percentage
        return min(1.0, (concrete_cover * public_spaces) / 1500)
    
    def _calculate_cool_pavement_potential(self, location_data: Dict) -> float:
        """Calculate potential for cool pavement installation"""
        road_network = location_data.get('road_network_density', 0.8)  # km/km²
        return min(1.0, road_network / 2.0)
    
    def _calculate_urban_forestry_potential(self, location_data: Dict) -> float:
        """Calculate potential for urban tree planting"""
        existing_vegetation = location_data.get('vegetation_cover', 30)
        available_space = 100 - location_data.get('built_up_area', 70)
        return min(1.0, (available_space * (100 - existing_vegetation)) / 3000)
    
    def _calculate_water_feature_potential(self, location_data: Dict) -> float:
        """Calculate potential for water-based cooling features"""
        existing_water_bodies = location_data.get('water_bodies_per_km2', 0.5)
        return min(1.0, existing_water_bodies / 2.0)  # Higher existing = more potential
    
    def generate_heat_mitigation_plan(self, location_data: Dict) -> Dict:
        """
        Generate comprehensive heat mitigation plan with priorities
        """
        analysis = self.analyze_heat_vulnerability(location_data)
        mitigation = analysis['mitigation_potential']
        
        # Priority ranking based on vulnerability and potential
        strategies = [
            {
                'strategy': 'Green Roof Initiative',
                'priority': mitigation['green_roof_potential'] * 0.7 + 
                           (analysis['vulnerability_score'] / 100) * 0.3,
                'implementation_cost': 'High',
                'effectiveness': 'High',
                'timeline_months': 24
            },
            {
                'strategy': 'Urban Tree Planting',
                'priority': mitigation['urban_forestry_potential'] * 0.8 + 
                           (analysis['vulnerability_score'] / 100) * 0.2,
                'implementation_cost': 'Medium',
                'effectiveness': 'High',
                'timeline_months': 12
            },
            {
                'strategy': 'Cool Pavement Installation',
                'priority': mitigation['cool_pavement_potential'] * 0.6 + 
                           (analysis['vulnerability_score'] / 100) * 0.4,
                'implementation_cost': 'Medium',
                'effectiveness': 'Medium',
                'timeline_months': 18
            },
            {
                'strategy': 'Shade Structure Deployment',
                'priority': mitigation['shade_structure_potential'] * 0.9 + 
                           (analysis['vulnerability_score'] / 100) * 0.1,
                'implementation_cost': 'Low',
                'effectiveness': 'Medium',
                'timeline_months': 6
            }
        ]
        
        # Sort by priority (highest first)
        strategies.sort(key=lambda x: x['priority'], reverse=True)
        
        return {
            'current_analysis': analysis,
            'mitigation_strategies': strategies,
            'estimated_timeline_months': sum(s['timeline_months'] for s in strategies) // len(strategies),
            'total_investment_required': self._estimate_investment(strategies),
            'expected_impact': self._calculate_expected_impact(analysis, strategies)
        }
    
    def _estimate_investment(self, strategies: List[Dict]) -> str:
        """Estimate investment requirements"""
        high_cost = len([s for s in strategies if s['implementation_cost'] == 'High'])
        medium_cost = len([s for s in strategies if s['implementation_cost'] == 'Medium'])
        low_cost = len([s for s in strategies if s['implementation_cost'] == 'Low'])
        
        return f"₹{high_cost * 50 + medium_cost * 25 + low_cost * 10} lakhs estimated"
    
    def _calculate_expected_impact(self, analysis: Dict, strategies: List[Dict]) -> Dict:
        """Calculate expected impact of mitigation strategies"""
        current_temp = analysis['surface_temperature']['surface_temperature']
        vulnerability = analysis['vulnerability_score']
        
        # Estimated reduction based on strategies
        temp_reduction = len(strategies) * 1.5  # °C reduction
        vulnerability_reduction = len(strategies) * 8  # Points reduction
        
        return {
            'expected_temperature_reduction': f"{temp_reduction:.1f}°C",
            'expected_vulnerability_improvement': f"{vulnerability_reduction} points",
            'projected_surface_temperature': f"{current_temp - temp_reduction:.1f}°C",
            'projected_vulnerability_score': max(0, vulnerability - vulnerability_reduction)
        }
    
    def _get_fallback_heat_data(self) -> Dict:
        """Fallback data when calculations fail"""
        return {
            'surface_temperature': 28.5,
            'air_temperature': 25.0,
            'uhi_effect': 3.5,
            'heat_stress_index': 0.45,
            'heat_risk_level': 'MODERATE',
            'confidence': 0.5,
            'timestamp': datetime.utcnow().isoformat()
        }

# Example usage
if __name__ == "__main__":
    # Initialize heat intelligence engine
    heat_engine = UrbanHeatIntelligence()
    
    # Sample location data
    sample_location = {
        'latitude': 12.9716,
        'longitude': 77.5946,
        'air_temperature': 32.5,
        'humidity': 65,
        'concrete_cover': 75,        # 75% concrete/impervious surface
        'vegetation_cover': 20,      # 20% vegetation
        'building_density': 85,      # 85% built-up area
        'industrial_activity': 0.4,  # Moderate industrial presence
        'population_density': 8000,  # people/km²
        'elderly_population': 18,    # 18% 65+ population
        'young_children': 15,        # 15% 0-5 population
        'chronic_illness_rate': 22,  # 22% with chronic conditions
        'low_income_rate': 35,       # 35% low income households
        'ac_coverage': 35,          # 35% homes with AC
        'urban_density': 75
    }
    
    # Calculate surface temperature
    surface_data = heat_engine.calculate_surface_temperature(sample_location)
    print("🌡️  ClimateRisk AI - Urban Heat Intelligence")
    print("=" * 50)
    print(f"Air Temperature: {surface_data['air_temperature']}°C")
    print(f"Surface Temperature: {surface_data['surface_temperature']}°C")
    print(f"UHI Effect: +{surface_data['uhi_effect']}°C")
    print(f"Heat Stress Index: {surface_data['heat_stress_index']}")
    print(f"Risk Level: {surface_data['heat_risk_level']}")
    print()
    
    # Generate mitigation plan
    mitigation_plan = heat_engine.generate_heat_mitigation_plan(sample_location)
    print("🔧 Top Heat Mitigation Strategy:")
    top_strategy = mitigation_plan['mitigation_strategies'][0]
    print(f"Priority: {top_strategy['strategy']}")
    print(f"Priority Score: {top_strategy['priority']:.2f}")
    print(f"Implementation Timeline: {top_strategy['timeline_months']} months")