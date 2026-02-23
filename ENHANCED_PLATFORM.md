# ClimateRisk AI - Enhanced Platform

## 🎯 Platform Overview

ClimateRisk AI is a comprehensive hyperlocal climate risk intelligence platform for India, providing street-level precision for climate risk scoring, portfolio analysis, and scenario modeling.

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)
```bash
# Start the complete platform
python start_platform.py
```

### Option 2: Manual Startup
```bash
# Terminal 1 - Start Backend
cd backend
python app/main.py

# Terminal 2 - Start Frontend  
cd frontend
npm install
npm start
```

## 🌐 Access Points

- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Frontend Dashboard**: http://localhost:3000
- **Health Check**: http://localhost:8000/health

## 🎨 Enhanced Features

### Backend (Python/FastAPI)
✅ **Advanced Risk Models**: Ensemble learning with XGBoost, Random Forest, Gradient Boosting
✅ **Real Data Integration**: Weather APIs, satellite data, IMD integration
✅ **Portfolio Analysis**: Multi-location risk aggregation and scenario modeling
✅ **Enterprise Security**: JWT authentication, role-based access control
✅ **Geospatial Capabilities**: PostGIS integration, coordinate validation
✅ **Comprehensive API**: RESTful endpoints with detailed documentation

### Frontend (React/Material-UI)
✅ **Interactive Dashboard**: Real-time risk visualization
✅ **Dynamic Maps**: Leaflet integration with risk overlays
✅ **Data Visualization**: Recharts for trend analysis and comparisons
✅ **Portfolio Views**: Multi-location risk aggregation displays
✅ **Scenario Modeling**: Climate future projections
✅ **Responsive Design**: Mobile-friendly interface

## 📊 Key Capabilities

### Risk Assessment
- **Flood Risk Engine**: Rainfall, drainage, terrain, soil analysis
- **Heat Risk Intelligence**: Urban heat island, green cover, building density
- **Multi-risk Scoring**: Combined vulnerability indices
- **Confidence Metrics**: Model uncertainty quantification
- **Real-time Updates**: Live data integration

### Portfolio Management
- **Multi-location Analysis**: Risk aggregation across property portfolios
- **Value-weighted Metrics**: Risk calculations weighted by asset value
- **Risk Concentration**: Identification of high-risk asset clusters
- **Scenario Planning**: Optimistic, moderate, and pessimistic projections
- **Automated Recommendations**: Actionable risk mitigation suggestions

### Enterprise Features
- **API Integration**: RESTful endpoints for system integration
- **Authentication**: Secure user management and access control
- **Audit Logging**: Comprehensive activity tracking
- **Compliance Ready**: Regulatory reporting capabilities
- **Scalable Architecture**: Cloud-ready deployment

## 🛠️ Technical Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Sources  │    │   Processing    │    │   Interfaces    │
│                 │    │                 │    │                 │
│ • Weather APIs  │───▶│ • ML Models     │───▶│ • REST API      │
│ • Satellite     │    │ • Risk Engine   │    │ • Dashboard     │
│ • GIS Data      │    │ • Analytics     │    │ • Mobile App    │
│ • IoT Sensors   │    │ • Portfolio Mgmt│    │ • Enterprise    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📈 Business Value

### For Insurance Companies
- **Risk Pricing**: Accurate premium calculation based on hyperlocal risk
- **Underwriting**: Automated risk assessment for property insurance
- **Portfolio Management**: Multi-location risk aggregation
- **Regulatory Compliance**: Climate risk disclosure reporting

### For Banks & Financial Institutions
- **Loan Risk Assessment**: Climate risk evaluation for property loans
- **ESG Compliance**: Climate risk disclosure and reporting
- **Portfolio Analysis**: Climate risk monitoring for investment portfolios
- **Stress Testing**: Scenario-based risk modeling

### For Real Estate Developers
- **Site Selection**: Risk-informed location decisions
- **Pre-construction Analysis**: Climate risk assessment before development
- **Design Optimization**: Risk-adaptive building design recommendations
- **Marketing Advantage**: Climate-resilient property certification

## 🚀 API Endpoints

### Core Endpoints
- `POST /api/v1/risk/score` - Comprehensive risk assessment
- `POST /api/v1/locations/` - Location management
- `GET /api/v1/locations/nearby/{lat}/{lng}` - Proximity search
- `POST /api/v1/portfolios/` - Portfolio creation and analysis
- `POST /api/v1/portfolios/{id}/scenario-analysis` - Scenario modeling

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User authentication
- `GET /api/v1/auth/me` - Current user information

## 📊 Sample Usage

### Risk Assessment API Call
```bash
curl -X POST "http://localhost:8000/api/v1/risk/score" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946,
    "rainfall_intensity": 25.0,
    "drainage_efficiency": 0.4,
    "terrain_slope": 1.5,
    "building_density": 0.6
  }'
```

### Response
```json
{
  "location": {
    "name": "Assessment Point (12.9716, 77.5946)",
    "latitude": 12.9716,
    "longitude": 77.5946
  },
  "flood_risk": {
    "risk_score": 0.331,
    "risk_level": "medium",
    "confidence_score": 0.85
  },
  "heat_risk": {
    "heat_risk_score": 0.65,
    "heat_risk_level": "medium"
  },
  "overall_risk_level": "medium",
  "recommendation": "Moderate risk - Enhanced risk management advised"
}
```

## 🎯 Development Commands

### Backend Development
```bash
cd backend
# Install dependencies
pip install -r requirements.txt

# Run development server
python app/main.py

# Run tests
python -m pytest
```

### Frontend Development
```bash
cd frontend
# Install dependencies
npm install

# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test
```

## 📦 Deployment

### Docker Deployment
```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Cloud Deployment
The platform is designed for cloud deployment on:
- **AWS**: EC2, RDS, S3, Lambda
- **Google Cloud**: Compute Engine, Cloud SQL, Cloud Storage
- **Azure**: Virtual Machines, Database for PostgreSQL, Storage

## 🔧 Configuration

### Environment Variables
Create `.env` file in backend directory:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/climate_risk
SECRET_KEY=your-secret-key-here
DEBUG=True
OPENWEATHER_API_KEY=your-api-key
```

### Database Setup
```sql
-- PostgreSQL with PostGIS extension required
CREATE EXTENSION IF NOT EXISTS postgis;
```

## 🤝 Support and Contact

**Technical Support**: support@climaterisk.ai
**Business Inquiries**: partnerships@climaterisk.ai
**Sales**: sales@climaterisk.ai

## 📄 License

This project is licensed under the MIT License.

---
*ClimateRisk AI - Building India's most accurate neighborhood-level climate risk prediction system*