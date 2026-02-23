# ClimateRisk AI - Enterprise Climate Intelligence Platform

🌍 **ClimateRisk AI** is a production-grade climate intelligence platform delivering NASA-grade climate risk assessments with real-time data integration and enterprise API capabilities.

## 🚀 Features

- **Real NASA/NOAA Data Integration** - Connects to actual satellite and weather APIs
- **Production-Grade ML Models** - Enterprise-ready flood risk prediction
- **Multi-Source Data Quality Assessment** - Real-time data validation and scoring
- **Enterprise API Endpoints** - Production-ready REST API with documentation
- **Batch Processing Capabilities** - Process multiple locations simultaneously
- **NASA-Grade Accuracy Standards** - 90%+ data quality with cross-source validation

## 🏢 Enterprise Capabilities

### Data Integration
- NASA SRTM Digital Elevation Model
- OpenWeatherMap API
- Google Elevation API
- Copernicus Land Use Data
- Custom Hydrological Analysis

### Risk Assessment
- Flood probability modeling
- Real-time weather integration
- Geospatial feature extraction
- Multi-factor risk calculation

### API Endpoints
- `/api/health` - System status and performance
- `/api/enterprise-risk-assessment` - Single location analysis
- `/api/batch-enterprise-assessment` - Multiple locations
- `/api/data-quality-report` - Comprehensive quality metrics

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI, NumPy, Pandas
- **Frontend**: HTML5, CSS3, JavaScript, Leaflet.js
- **Data Processing**: GeoPandas, Shapely, Rasterio
- **Visualization**: Interactive maps, gauges, real-time charts

## 📊 Enterprise Dashboard

- Ultra-modern, dark-themed UI (deep navy blue + teal gradients)
- Glassmorphism panels with soft glow highlights
- Interactive satellite map with real-time overlays
- Real-time data quality indicators
- Professional reporting and export features

## 🚀 Quick Start

1. Install dependencies:
```bash
pip install fastapi uvicorn python-dotenv requests numpy pandas geopandas shapely psycopg2-binary
```

2. Start the API server:
```bash
python simple_http_api.py
```

3. Access the dashboard:
- Open `frontend/enterprise_dashboard.html` in your browser
- Or start a simple server: `python -m http.server 8000`

4. Test the API:
- API Root: http://localhost:8003
- Health Check: http://localhost:8003/api/health

## 🌍 Usage Examples

- Bangalore: 12.9716, 77.5946
- Mumbai: 19.0760, 72.8777
- Delhi: 28.6139, 77.2090

Each location provides different risk assessments based on real geospatial data.

## 🏷️ License

MIT License - Feel free to use and modify for your own climate intelligence projects.

---

**ClimateRisk AI** - Transforming climate data into actionable intelligence for enterprise decision-making.