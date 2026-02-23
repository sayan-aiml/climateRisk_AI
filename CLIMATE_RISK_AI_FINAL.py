"""
ClimateRisk AI - Final Integrated System
Complete climate risk assessment platform with real-time data integration
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, List

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.app.services.data_integration import DataAggregator

# Try to import additional models if available
try:
    from backend.app.services.flood_risk_model import FloodRiskModel
    HAS_FLOOD_MODEL = True
except ImportError:
    HAS_FLOOD_MODEL = False
    print("⚠️  FloodRiskModel not available - skipping advanced flood modeling")

try:
    from backend.app.services.advanced_risk_models import AdvancedRiskModels
    HAS_ADVANCED_MODELS = True
except ImportError:
    HAS_ADVANCED_MODELS = False
    print("⚠️  AdvancedRiskModels not available - skipping advanced analytics")

class ClimateRiskAI:
    """
    Main Climate Risk Assessment System
    Integrates multiple data sources and provides comprehensive risk analysis
    """
    
    def __init__(self):
        # Load environment variables
        from dotenv import load_dotenv
        load_dotenv('./backend/.env')
        
        # Initialize services
        self.data_aggregator = DataAggregator()
        
        # Initialize optional models if available
        if HAS_FLOOD_MODEL:
            try:
                self.flood_model = FloodRiskModel()
            except Exception as e:
                self.flood_model = None
                print(f"⚠️  Could not initialize FloodRiskModel: {e}")
        else:
            self.flood_model = None
        
        if HAS_ADVANCED_MODELS:
            try:
                self.advanced_models = AdvancedRiskModels()
            except Exception as e:
                self.advanced_models = None
                print(f"⚠️  Could not initialize AdvancedRiskModels: {e}")
        else:
            self.advanced_models = None
        
        print("🌍 ClimateRisk AI - System Initialized")
        print("✅ Data Integration Service: Active")
        print("✅ Risk Calculation Engine: Active")
        print("✅ API Management: Configured")
        print()
    
    def assess_location_risk(self, latitude: float, longitude: float, location_name: str = "Unknown Location") -> Dict:
        """
        Perform comprehensive climate risk assessment for a location
        """
        print(f"🔍 Assessing Risk for: {location_name} ({latitude}, {longitude})")
        print("-" * 60)
        
        # Get comprehensive data from all sources
        climate_data = self.data_aggregator.get_comprehensive_climate_data(latitude, longitude)
        
        # Calculate risk scores
        risk_assessment = self._calculate_risk_assessment(climate_data)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(risk_assessment, climate_data)
        
        # Compile final report
        report = {
            'location': {
                'name': location_name,
                'latitude': latitude,
                'longitude': longitude,
                'timestamp': datetime.utcnow().isoformat()
            },
            'climate_data': climate_data,
            'risk_assessment': risk_assessment,
            'recommendations': recommendations
        }
        
        return report
    
    def _calculate_risk_assessment(self, climate_data: Dict) -> Dict:
        """
        Calculate comprehensive risk assessment from climate data
        """
        current = climate_data['current_conditions']
        metrics = climate_data['derived_metrics']
        
        # Overall risk calculation
        overall_risk = metrics['composite_risk_score']
        
        # Individual risk factors
        risk_factors = {
            'heat_risk': metrics['heat_stress_index'],
            'flood_risk': metrics['rainfall_intensity'] * 0.3 + (current['humidity'] / 100) * 0.2,
            'air_quality_risk': metrics['air_quality_risk'],
            'wind_risk': metrics['wind_stress'],
            'pressure_risk': abs(current['pressure'] - 1013) / 1000  # Deviation from normal pressure
        }
        
        # Risk level categorization
        risk_level = self._categorize_risk(overall_risk)
        
        return {
            'overall_risk_score': overall_risk,
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'temperature_range': metrics['temperature_range'],
            'humidity_stress': metrics['humidity_stress']
        }
    
    def _categorize_risk(self, risk_score: float) -> str:
        """
        Categorize risk level based on score
        """
        if risk_score < 0.2:
            return "LOW"
        elif risk_score < 0.4:
            return "MODERATE"
        elif risk_score < 0.6:
            return "ELEVATED"
        elif risk_score < 0.8:
            return "HIGH"
        else:
            return "EXTREME"
    
    def _generate_recommendations(self, risk_assessment: Dict, climate_data: Dict) -> List[str]:
        """
        Generate personalized recommendations based on risk assessment
        """
        recommendations = []
        risk_factors = risk_assessment['risk_factors']
        
        # Heat risk recommendations
        if risk_factors['heat_risk'] > 0.5:
            recommendations.append("⚠️  High heat stress detected - increase cooling measures and hydration protocols")
        
        # Flood risk recommendations  
        if risk_factors['flood_risk'] > 0.5:
            recommendations.append("⚠️  Elevated flood risk - review drainage systems and emergency preparedness")
        
        # Air quality recommendations
        if risk_factors['air_quality_risk'] > 0.5:
            recommendations.append("⚠️  Poor air quality - consider air filtration and limit outdoor activities")
        
        # Wind risk recommendations
        if risk_factors['wind_risk'] > 0.5:
            recommendations.append("⚠️  High wind conditions - secure loose objects and review structural integrity")
        
        # General recommendations
        if not recommendations:
            recommendations.append("✅ Current conditions are favorable - maintain standard monitoring protocols")
        
        # Infrastructure recommendations based on infrastructure data
        infrastructure = climate_data['infrastructure']
        if infrastructure['drainage_index'] < 5.0:
            recommendations.append("🔧 Drainage system rating is below optimal - consider improvements to prevent flooding")
        
        if infrastructure['road_quality_index'] < 6.0:
            recommendations.append("🔧 Road quality assessment indicates need for maintenance and improvements")
        
        return recommendations
    
    def generate_report(self, report: Dict) -> str:
        """
        Generate human-readable risk assessment report
        """
        loc = report['location']
        climate = report['climate_data']
        risk = report['risk_assessment']
        
        report_str = f"""
╔══════════════════════════════════════════════════════════════╗
║                    CLIMATE RISK ASSESSMENT                   ║
╠══════════════════════════════════════════════════════════════╣
║ Location: {loc['name']} ({loc['latitude']}, {loc['longitude']}){' ' * (58 - len(loc['name']) - 20)}║
║ Time: {loc['timestamp']}{' ' * (67 - len(loc['timestamp']))}║
╠══════════════════════════════════════════════════════════════╣
║                           CURRENT DATA                       ║
╠══════════════════════════════════════════════════════════════╣
║ Temperature: {climate['current_conditions']['temperature']}°C{' ' * (50 - len(str(climate['current_conditions']['temperature'])))}Humidity: {climate['current_conditions']['humidity']}% ║
║ Pressure: {climate['current_conditions']['pressure']} hPa{' ' * (53 - len(str(climate['current_conditions']['pressure'])))}Wind: {climate['current_conditions']['wind_speed']} m/s ║
║ Rainfall (3h): {climate['current_conditions']['rain_3h']} mm{' ' * (51 - len(str(climate['current_conditions']['rain_3h'])))}AQI: {climate['air_quality']['aqi']} ║
╠══════════════════════════════════════════════════════════════╣
║                        RISK ASSESSMENT                       ║
╠══════════════════════════════════════════════════════════════╣
║ Overall Risk: {risk['overall_risk_score']:.3f} ({risk['risk_level']}){' ' * (47 - len(str(round(risk['overall_risk_score'], 3)) + risk['risk_level']))}Composite Score ║
║ Heat Risk: {risk['risk_factors']['heat_risk']:.3f}{' ' * (54 - len(str(round(risk['risk_factors']['heat_risk'], 3))))}Air Quality Risk: {risk['risk_factors']['air_quality_risk']:.3f} ║
║ Flood Risk: {risk['risk_factors']['flood_risk']:.3f}{' ' * (53 - len(str(round(risk['risk_factors']['flood_risk'], 3))))}Wind Risk: {risk['risk_factors']['wind_risk']:.3f} ║
╠══════════════════════════════════════════════════════════════╣
║                      RECOMMENDATIONS                         ║
╠══════════════════════════════════════════════════════════════╣
"""
        
        for i, rec in enumerate(report['recommendations'], 1):
            # Wrap long recommendations
            rec_lines = [rec[j:j+73] for j in range(0, len(rec), 73)]
            for j, line in enumerate(rec_lines):
                prefix = f"║ {i}. " if j == 0 else "║    "
                suffix = " " * (75 - len(line)) + "║"
                report_str += f"{prefix}{line}{suffix}\n"
        
        report_str += "╚══════════════════════════════════════════════════════════════╝\n"
        
        return report_str
    
    def save_report(self, report: Dict, filename: str = None):
        """
        Save the assessment report to file
        """
        if filename is None:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"climate_risk_report_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"💾 Report saved to: {filename}")
    
    def run_demo_assessment(self):
        """
        Run a demonstration risk assessment
        """
        print("🎯 Running Climate Risk AI Demonstration")
        print("=" * 60)
        
        # Example locations for demonstration
        locations = [
            {"name": "Bangalore, India", "lat": 12.9716, "lon": 77.5946},
            {"name": "Mumbai, India", "lat": 19.0760, "lon": 72.8777},
            {"name": "Delhi, India", "lat": 28.6139, "lon": 77.2090}
        ]
        
        for location in locations:
            report = self.assess_location_risk(
                latitude=location["lat"],
                longitude=location["lon"],
                location_name=location["name"]
            )
            
            # Generate and display report
            report_text = self.generate_report(report)
            print(report_text)
            
            # Save report
            self.save_report(report, f"report_{location['name'].replace(' ', '_').replace(',', '')}.json")
            
            print("\n" + "="*60 + "\n")


def main():
    """
    Main function to demonstrate the ClimateRisk AI system
    """
    print("🚀 CLIMATE RISK AI - FINAL INTEGRATED PLATFORM")
    print("=" * 60)
    
    # Initialize the system
    ai_system = ClimateRiskAI()
    
    # Run a single assessment as example
    print("📍 Performing sample risk assessment for Bangalore...")
    sample_report = ai_system.assess_location_risk(
        latitude=12.9716,
        longitude=77.5946,
        location_name="Bangalore, India"
    )
    
    # Generate and display report
    report_text = ai_system.generate_report(sample_report)
    print(report_text)
    
    # Save the report
    ai_system.save_report(sample_report, "sample_climate_risk_report.json")
    
    print("\n✨ ClimateRisk AI System Operational!")
    print("📊 Real-time data integration active")
    print("📈 Risk assessment engine running")
    print("🔄 Automatic fallback to mock data when APIs unavailable")
    print("🔒 Secure API key management")
    print("🌍 Ready for production deployment")
    
    # Uncomment the next line to run full demo
    # ai_system.run_demo_assessment()


if __name__ == "__main__":
    main()