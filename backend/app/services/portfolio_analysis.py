"""
ClimateRisk AI - Portfolio Risk Analysis
Multi-location risk aggregation and portfolio management
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from uuid import uuid4
import logging
from app.services.advanced_risk_models import AdvancedFloodRiskModel, HeatRiskModel
from app.services.data_integration import DataAggregator

logger = logging.getLogger(__name__)

class PortfolioManager:
    """Manages multi-location risk portfolios"""
    
    def __init__(self):
        self.flood_model = AdvancedFloodRiskModel()
        self.heat_model = HeatRiskModel()
        self.data_aggregator = DataAggregator()
        self.portfolios = {}  # In-memory storage
    
    def create_portfolio(self, name: str, user_id: str, locations: List[Dict]) -> Dict:
        """Create a new risk portfolio"""
        portfolio_id = str(uuid4())
        
        # Analyze each location
        location_analyses = []
        total_value = 0
        
        for location in locations:
            analysis = self._analyze_location(location)
            location_analyses.append(analysis)
            total_value += location.get('value', 0)
        
        # Calculate portfolio-level metrics
        portfolio_metrics = self._calculate_portfolio_metrics(location_analyses, total_value)
        
        # Generate recommendations
        recommendations = self._generate_portfolio_recommendations(portfolio_metrics, location_analyses)
        
        portfolio = {
            'id': portfolio_id,
            'name': name,
            'user_id': user_id,
            'created_at': datetime.utcnow().isoformat(),
            'locations': location_analyses,
            'metrics': portfolio_metrics,
            'recommendations': recommendations,
            'total_value': total_value,
            'location_count': len(locations)
        }
        
        self.portfolios[portfolio_id] = portfolio
        return portfolio
    
    def _analyze_location(self, location: Dict) -> Dict:
        """Analyze individual location risk"""
        try:
            lat = location['latitude']
            lng = location['longitude']
            
            # Get comprehensive climate data
            climate_data = self.data_aggregator.get_comprehensive_climate_data(lat, lng)
            
            # Prepare risk assessment data
            risk_data = {
                'rainfall_intensity': climate_data['derived_metrics']['rainfall_intensity'],
                'drainage_efficiency': location.get('drainage_efficiency', 0.6),
                'terrain_slope': location.get('terrain_slope', 1.5),
                'soil_permeability': location.get('soil_permeability', 2.0),
                'elevation_difference': location.get('elevation_difference', 0.8),
                'building_density': location.get('building_density', 0.6),
                'green_cover_percent': location.get('green_cover_percent', 30),
                'population_density': location.get('population_density', 5000),
                'accumulated_rainfall_24h': climate_data['current_conditions'].get('rain_3h', 0) * 8,
                'historical_flood_frequency': location.get('historical_flood_frequency', 0.1)
            }
            
            # Get risk predictions
            flood_risk = self.flood_model.predict_risk(risk_data)
            heat_risk = self.heat_model.predict_heat_risk(risk_data)
            
            return {
                'location_id': location.get('id', str(uuid4())),
                'name': location.get('name', f"Location ({lat:.4f}, {lng:.4f})"),
                'coordinates': {'latitude': lat, 'longitude': lng},
                'value': location.get('value', 0),
                'area_sqm': location.get('area_sqm', 1000),
                'flood_risk': flood_risk,
                'heat_risk': heat_risk,
                'climate_data': climate_data,
                'risk_category': self._categorize_location_risk(flood_risk['risk_score'], heat_risk['heat_risk_score'])
            }
            
        except Exception as e:
            logger.error(f"Error analyzing location: {e}")
            return {
                'location_id': location.get('id', str(uuid4())),
                'name': location.get('name', 'Unknown Location'),
                'error': str(e)
            }
    
    def _calculate_portfolio_metrics(self, location_analyses: List[Dict], total_value: float) -> Dict:
        """Calculate portfolio-level risk metrics"""
        # Filter out failed analyses
        successful_analyses = [loc for loc in location_analyses if 'error' not in loc]
        
        if not successful_analyses:
            return {'error': 'No successful location analyses'}
        
        # Extract risk scores
        flood_scores = [loc['flood_risk']['risk_score'] for loc in successful_analyses]
        heat_scores = [loc['heat_risk']['heat_risk_score'] for loc in successful_analyses]
        values = [loc['value'] for loc in successful_analyses]
        
        # Weighted averages (by value)
        total_weighted_value = sum(values) or 1  # Avoid division by zero
        weighted_flood = sum(score * value for score, value in zip(flood_scores, values)) / total_weighted_value
        weighted_heat = sum(score * value for score, value in zip(heat_scores, values)) / total_weighted_value
        
        # Simple averages
        avg_flood = np.mean(flood_scores)
        avg_heat = np.mean(heat_scores)
        
        # Risk distribution
        risk_categories = [loc['risk_category'] for loc in successful_analyses]
        risk_distribution = {
            category: risk_categories.count(category) 
            for category in set(risk_categories)
        }
        
        # High-risk concentration
        high_risk_locations = [loc for loc in successful_analyses 
                              if loc['risk_category'] in ['high', 'critical']]
        high_risk_percentage = len(high_risk_locations) / len(successful_analyses)
        high_risk_value = sum(loc['value'] for loc in high_risk_locations)
        high_risk_value_percentage = high_risk_value / total_value if total_value > 0 else 0
        
        # Portfolio risk level
        portfolio_risk_score = (weighted_flood + weighted_heat) / 2
        portfolio_risk_level = self._determine_portfolio_risk_level(portfolio_risk_score)
        
        return {
            'portfolio_risk_score': round(portfolio_risk_score, 4),
            'portfolio_risk_level': portfolio_risk_level,
            'weighted_flood_risk': round(weighted_flood, 4),
            'weighted_heat_risk': round(weighted_heat, 4),
            'average_flood_risk': round(avg_flood, 4),
            'average_heat_risk': round(avg_heat, 4),
            'high_risk_percentage': round(high_risk_percentage, 4),
            'high_risk_value_percentage': round(high_risk_value_percentage, 4),
            'risk_distribution': risk_distribution,
            'total_locations_analyzed': len(successful_analyses),
            'analysis_coverage': len(successful_analyses) / len(location_analyses)
        }
    
    def _categorize_location_risk(self, flood_score: float, heat_score: float) -> str:
        """Categorize location based on combined risk scores"""
        combined_score = (flood_score + heat_score) / 2
        
        if combined_score < 0.25:
            return 'very_low'
        elif combined_score < 0.4:
            return 'low'
        elif combined_score < 0.6:
            return 'medium'
        elif combined_score < 0.8:
            return 'high'
        else:
            return 'critical'
    
    def _determine_portfolio_risk_level(self, risk_score: float) -> str:
        """Determine overall portfolio risk level"""
        if risk_score < 0.3:
            return 'low'
        elif risk_score < 0.5:
            return 'medium'
        elif risk_score < 0.7:
            return 'high'
        else:
            return 'critical'
    
    def _generate_portfolio_recommendations(self, metrics: Dict, location_analyses: List[Dict]) -> List[str]:
        """Generate portfolio-level recommendations"""
        recommendations = []
        
        # Portfolio risk level recommendations
        risk_level = metrics.get('portfolio_risk_level', 'unknown')
        if risk_level == 'high':
            recommendations.append("Portfolio has high overall climate risk. Consider diversification to lower-risk areas.")
            recommendations.append("Implement comprehensive risk mitigation across high-risk locations.")
        elif risk_level == 'critical':
            recommendations.append("Portfolio faces critical climate risks. Immediate risk reduction measures required.")
            recommendations.append("Consider divesting from highest-risk locations or securing adequate insurance coverage.")
        
        # Concentration risk
        high_risk_pct = metrics.get('high_risk_percentage', 0)
        if high_risk_pct > 0.3:
            recommendations.append(f"High concentration of risk ({high_risk_pct:.1%} of locations). Diversification recommended.")
        
        # Value concentration
        high_risk_value_pct = metrics.get('high_risk_value_percentage', 0)
        if high_risk_value_pct > 0.5:
            recommendations.append(f"High-value concentration in risky locations ({high_risk_value_pct:.1%}). Consider rebalancing.")
        
        # Specific location recommendations
        critical_locations = [loc for loc in location_analyses 
                             if loc.get('risk_category') == 'critical' and 'error' not in loc]
        
        if critical_locations:
            recommendations.append(f"Critical risk identified in {len(critical_locations)} locations. Immediate attention required.")
        
        # General recommendations
        recommendations.append("Regular portfolio risk monitoring and rebalancing recommended.")
        recommendations.append("Consider climate risk insurance for high-value properties.")
        recommendations.append("Stay updated on regional climate projections and policy changes.")
        
        return recommendations
    
    def get_portfolio(self, portfolio_id: str) -> Optional[Dict]:
        """Retrieve portfolio by ID"""
        return self.portfolios.get(portfolio_id)
    
    def list_portfolios(self, user_id: str) -> List[Dict]:
        """List portfolios for a user"""
        return [portfolio for portfolio in self.portfolios.values() 
                if portfolio['user_id'] == user_id]
    
    def update_portfolio(self, portfolio_id: str, updates: Dict) -> Optional[Dict]:
        """Update portfolio information"""
        if portfolio_id in self.portfolios:
            portfolio = self.portfolios[portfolio_id]
            portfolio.update(updates)
            portfolio['updated_at'] = datetime.utcnow().isoformat()
            return portfolio
        return None
    
    def delete_portfolio(self, portfolio_id: str) -> bool:
        """Delete a portfolio"""
        if portfolio_id in self.portfolios:
            del self.portfolios[portfolio_id]
            return True
        return False

class ScenarioAnalyzer:
    """Analyze portfolio performance under different climate scenarios"""
    
    def __init__(self, portfolio_manager: PortfolioManager):
        self.portfolio_manager = portfolio_manager
    
    def analyze_scenario(self, portfolio_id: str, scenario: str = 'moderate') -> Dict:
        """Analyze portfolio under different climate scenarios"""
        portfolio = self.portfolio_manager.get_portfolio(portfolio_id)
        if not portfolio:
            raise ValueError("Portfolio not found")
        
        # Scenario multipliers for risk scores
        scenario_multipliers = {
            'optimistic': 0.8,    # 20% reduction in risk
            'moderate': 1.0,      # Current conditions
            'pessimistic': 1.5,   # 50% increase in risk
            'extreme': 2.0        # 100% increase in risk
        }
        
        multiplier = scenario_multipliers.get(scenario, 1.0)
        
        # Apply scenario to each location
        scenario_locations = []
        for location in portfolio['locations']:
            if 'error' not in location:
                # Apply scenario multiplier to risk scores
                adjusted_flood_score = min(1.0, location['flood_risk']['risk_score'] * multiplier)
                adjusted_heat_score = min(1.0, location['heat_risk']['heat_risk_score'] * multiplier)
                
                # Recalculate risk categories
                adjusted_category = self.portfolio_manager._categorize_location_risk(
                    adjusted_flood_score, adjusted_heat_score
                )
                
                scenario_location = location.copy()
                scenario_location['flood_risk']['risk_score'] = adjusted_flood_score
                scenario_location['heat_risk']['heat_risk_score'] = adjusted_heat_score
                scenario_location['risk_category'] = adjusted_category
                scenario_locations.append(scenario_location)
            else:
                scenario_locations.append(location)
        
        # Recalculate portfolio metrics
        total_value = portfolio['total_value']
        scenario_metrics = self.portfolio_manager._calculate_portfolio_metrics(
            scenario_locations, total_value
        )
        
        # Generate scenario-specific recommendations
        scenario_recommendations = self._generate_scenario_recommendations(
            scenario, scenario_metrics
        )
        
        return {
            'scenario': scenario,
            'original_portfolio': portfolio,
            'scenario_analysis': {
                'locations': scenario_locations,
                'metrics': scenario_metrics,
                'recommendations': scenario_recommendations
            },
            'risk_impact': self._calculate_risk_impact(portfolio['metrics'], scenario_metrics),
            'analysis_timestamp': datetime.utcnow().isoformat()
        }
    
    def _generate_scenario_recommendations(self, scenario: str, metrics: Dict) -> List[str]:
        """Generate recommendations based on scenario"""
        recommendations = []
        
        if scenario == 'pessimistic':
            recommendations.append("Under pessimistic scenario, implement aggressive risk mitigation measures.")
            recommendations.append("Consider stress-testing portfolio against extreme climate events.")
        elif scenario == 'extreme':
            recommendations.append("Extreme scenario indicates severe portfolio vulnerability.")
            recommendations.append("Immediate strategic portfolio restructuring recommended.")
            recommendations.append("Secure comprehensive climate risk insurance coverage.")
        elif scenario == 'optimistic':
            recommendations.append("Optimistic scenario suggests favorable risk environment.")
            recommendations.append("Consider strategic expansion opportunities in lower-risk areas.")
        
        # Add general risk management recommendations
        risk_level = metrics.get('portfolio_risk_level', 'unknown')
        if risk_level in ['high', 'critical']:
            recommendations.append("Regardless of scenario, maintain robust risk management practices.")
        
        return recommendations
    
    def _calculate_risk_impact(self, original_metrics: Dict, scenario_metrics: Dict) -> Dict:
        """Calculate the impact of scenario on portfolio risk"""
        return {
            'flood_risk_change': scenario_metrics['weighted_flood_risk'] - original_metrics['weighted_flood_risk'],
            'heat_risk_change': scenario_metrics['weighted_heat_risk'] - original_metrics['weighted_heat_risk'],
            'portfolio_risk_change': scenario_metrics['portfolio_risk_score'] - original_metrics['portfolio_risk_score'],
            'high_risk_percentage_change': scenario_metrics['high_risk_percentage'] - original_metrics['high_risk_percentage']
        }

# Example usage
if __name__ == "__main__":
    # Initialize portfolio manager
    portfolio_manager = PortfolioManager()
    
    # Create sample portfolio
    sample_locations = [
        {
            'name': 'Bangalore Office',
            'latitude': 12.9716,
            'longitude': 77.5946,
            'value': 50000000,  # 50 million INR
            'area_sqm': 2000,
            'building_density': 0.7,
            'green_cover_percent': 25
        },
        {
            'name': 'Mumbai Warehouse',
            'latitude': 19.0760,
            'longitude': 72.8777,
            'value': 30000000,  # 30 million INR
            'area_sqm': 5000,
            'building_density': 0.8,
            'green_cover_percent': 15
        },
        {
            'name': 'Chennai Retail',
            'latitude': 13.0827,
            'longitude': 80.2707,
            'value': 25000000,  # 25 million INR
            'area_sqm': 1500,
            'building_density': 0.9,
            'green_cover_percent': 10
        }
    ]
    
    print("📊 ClimateRisk AI - Portfolio Risk Analysis Demo")
    print("=" * 60)
    
    # Create portfolio
    portfolio = portfolio_manager.create_portfolio(
        name="Real Estate Investment Portfolio",
        user_id="demo_user_001",
        locations=sample_locations
    )
    
    print(f"💼 Portfolio: {portfolio['name']}")
    print(f"   Total Value: ₹{portfolio['total_value']:,}")
    print(f"   Locations: {portfolio['location_count']}")
    print(f"   Portfolio Risk Level: {portfolio['metrics']['portfolio_risk_level'].upper()}")
    print(f"   Weighted Flood Risk: {portfolio['metrics']['weighted_flood_risk']:.3f}")
    print(f"   Weighted Heat Risk: {portfolio['metrics']['weighted_heat_risk']:.3f}")
    print(f"   High Risk Locations: {portfolio['metrics']['high_risk_percentage']:.1%}")
    
    print(f"\n📍 Location Analysis:")
    for location in portfolio['locations']:
        if 'error' not in location:
            print(f"   🏢 {location['name']}")
            print(f"      Flood Risk: {location['flood_risk']['risk_level'].upper()} ({location['flood_risk']['risk_score']:.3f})")
            print(f"      Heat Risk: {location['heat_risk']['heat_risk_level'].upper()} ({location['heat_risk']['heat_risk_score']:.3f})")
            print(f"      Risk Category: {location['risk_category'].upper()}")
            print(f"      Value: ₹{location['value']:,}")
    
    print(f"\n💡 Portfolio Recommendations:")
    for i, recommendation in enumerate(portfolio['recommendations'][:5], 1):
        print(f"   {i}. {recommendation}")
    
    # Scenario analysis
    print(f"\n🔮 Scenario Analysis:")
    scenario_analyzer = ScenarioAnalyzer(portfolio_manager)
    
    scenarios = ['moderate', 'pessimistic', 'extreme']
    for scenario in scenarios:
        scenario_analysis = scenario_analyzer.analyze_scenario(portfolio['id'], scenario)
        impact = scenario_analysis['risk_impact']
        print(f"   {scenario.upper()} Scenario:")
        print(f"      Portfolio Risk Change: {impact['portfolio_risk_change']:+.3f}")
        print(f"      High Risk Increase: {impact['high_risk_percentage_change']:+.1%}")