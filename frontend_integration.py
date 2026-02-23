"""
ClimateRisk AI - System Verification and Frontend Integration
"""

import requests
import json
import time

def verify_system():
    """Verify all system components are working"""
    print("🔍 CLIMERISK AI - SYSTEM VERIFICATION")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    results = []
    
    # Test 1: Health Check
    print("Test 1: Health Check")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"  ✅ Status: {health['status']}")
            print(f"  📊 Locations: {health['locations_count']}")
            print(f"  📈 Assessments: {health['assessments_count']}")
            results.append(True)
        else:
            print(f"  ❌ Failed: {response.status_code}")
            results.append(False)
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results.append(False)
    
    # Test 2: API Endpoints
    print("\nTest 2: API Information")
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            api_info = response.json()
            print(f"  ✅ {api_info['name']} v{api_info['version']}")
            print("  🌐 Endpoints:")
            for endpoint, desc in api_info['endpoints'].items():
                print(f"    {endpoint}: {desc}")
            results.append(True)
        else:
            print(f"  ❌ Failed: {response.status_code}")
            results.append(False)
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results.append(False)
    
    # Test 3: Location Creation
    print("\nTest 3: Location Management")
    try:
        location_data = {
            "name": "Test Location - Hyderabad",
            "city": "Hyderabad",
            "state": "Telangana",
            "latitude": 17.3850,
            "longitude": 78.4867,
            "elevation": 542.0
        }
        response = requests.post(f"{base_url}/api/v1/locations/", json=location_data, timeout=10)
        if response.status_code == 201:
            location = response.json()
            print(f"  ✅ Created: {location['name']}")
            print(f"  📍 {location['latitude']}, {location['longitude']}")
            results.append(True)
        else:
            print(f"  ❌ Failed: {response.status_code}")
            results.append(False)
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results.append(False)
    
    # Test 4: Risk Assessment
    print("\nTest 4: Risk Assessment")
    try:
        risk_data = {
            "latitude": 17.3850,
            "longitude": 78.4867,
            "rainfall_intensity": 30.0,
            "drainage_efficiency": 0.35,
            "terrain_slope": 2.0,
            "building_density": 0.7
        }
        response = requests.post(f"{base_url}/api/v1/risk/score", json=risk_data, timeout=15)
        if response.status_code == 200:
            result = response.json()
            print(f"  ✅ {result['location']['name']}")
            print(f"  🌊 Flood: {result['flood_risk']['risk_score']:.3f} ({result['flood_risk']['risk_level']})")
            print(f"  🔥 Heat: {result['heat_risk']['heat_risk_score']:.3f} ({result['heat_risk']['heat_risk_level']})")
            print(f"  📊 Overall: {result['overall_risk_level'].upper()}")
            results.append(True)
        else:
            print(f"  ❌ Failed: {response.status_code}")
            results.append(False)
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results.append(False)
    
    # Summary
    print("\n" + "=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"📊 VERIFICATION RESULTS: {passed}/{total} tests passed")
    print(f"🎯 SUCCESS RATE: {passed/total*100:.1f}%")
    
    if passed == total:
        print("✅ ALL SYSTEMS OPERATIONAL")
        return True
    else:
        print("❌ SOME COMPONENTS NEED ATTENTION")
        return False

def create_frontend_integration():
    """Create enhanced frontend with backend integration"""
    print("\n🎨 CREATING ENHANCED FRONTEND")
    print("=" * 50)
    
    # Create enhanced React components
    frontend_files = {
        "src/components/RiskDashboard.js": """
import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
  CircularProgress,
  Box
} from '@mui/material';
import {
  LocationOn,
  Flood,
  WbSunny,
  Assessment,
  Cloud,
  TrendingUp,
  Map
} from '@mui/icons-material';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts';

const API_BASE_URL = 'http://localhost:8000';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

function RiskDashboard() {
  const [location, setLocation] = useState('');
  const [coordinates, setCoordinates] = useState({ lat: 12.9716, lng: 77.5946 });
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [locations, setLocations] = useState([]);
  const [portfolioData, setPortfolioData] = useState(null);

  // Sample data for charts
  const riskTrendData = [
    { month: 'Jan', flood: 0.25, heat: 0.15 },
    { month: 'Feb', flood: 0.30, heat: 0.20 },
    { month: 'Mar', flood: 0.45, heat: 0.35 },
    { month: 'Apr', flood: 0.65, heat: 0.55 },
    { month: 'May', flood: 0.75, heat: 0.70 },
    { month: 'Jun', flood: 0.82, heat: 0.78 },
  ];

  const cityRiskData = [
    { name: 'Bangalore', flood: 0.45, heat: 0.55 },
    { name: 'Mumbai', flood: 0.75, heat: 0.65 },
    { name: 'Chennai', flood: 0.60, heat: 0.70 },
    { name: 'Delhi', flood: 0.35, heat: 0.80 },
    { name: 'Hyderabad', flood: 0.40, heat: 0.65 },
  ];

  const riskDistributionData = [
    { name: 'Low Risk', value: 35 },
    { name: 'Medium Risk', value: 45 },
    { name: 'High Risk', value: 15 },
    { name: 'Critical Risk', value: 5 },
  ];

  const handleRiskAssessment = async () => {
    if (!location.trim()) {
      setError('Please enter a location');
      return;
    }

    setLoading(true);
    setError('');
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/risk/score`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          latitude: coordinates.lat,
          longitude: coordinates.lng,
          rainfall_intensity: 25.0,
          drainage_efficiency: 0.4,
          terrain_slope: 1.5,
          building_density: 0.6
        })
      });

      if (response.ok) {
        const data = await response.json();
        setRiskData(data);
        setError('');
      } else {
        setError('Failed to fetch risk data');
      }
    } catch (err) {
      setError('Network error. Please check if the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (level) => {
    switch (level) {
      case 'low': return '#4caf50';
      case 'medium': return '#ff9800';
      case 'high': return '#f44336';
      case 'critical': return '#d32f2f';
      default: return '#9e9e9e';
    }
  };

  const getRiskLevelText = (level) => {
    return level.charAt(0).toUpperCase() + level.slice(1);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Header */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Cloud sx={{ fontSize: 40, color: 'primary.main', mr: 2 }} />
                <Typography variant="h4" component="h1">
                  ClimateRisk AI Dashboard
                </Typography>
              </Box>
              <Typography variant="subtitle1" color="text.secondary">
                Hyperlocal climate risk intelligence for India
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Risk Assessment Panel */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                <LocationOn sx={{ mr: 1 }} />
                Risk Assessment
              </Typography>
              
              <TextField
                fullWidth
                label="Location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="Enter city or location"
                sx={{ mb: 2 }}
              />
              
              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>Risk Type</InputLabel>
                <Select defaultValue="all">
                  <MenuItem value="all">All Risks</MenuItem>
                  <MenuItem value="flood">Flood Risk</MenuItem>
                  <MenuItem value="heat">Heat Risk</MenuItem>
                  <MenuItem value="combined">Combined Risk</MenuItem>
                </Select>
              </FormControl>
              
              <Button
                fullWidth
                variant="contained"
                onClick={handleRiskAssessment}
                disabled={loading}
                startIcon={loading ? <CircularProgress size={20} /> : <Assessment />}
              >
                {loading ? 'Analyzing...' : 'Assess Risk'}
              </Button>
            </CardContent>
          </Card>

          {/* Risk Summary */}
          {riskData && (
            <Card sx={{ mt: 2 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Risk Summary
                </Typography>
                
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    Location: {riskData.location.name}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Coordinates: {riskData.location.latitude}, {riskData.location.longitude}
                  </Typography>
                </Box>
                
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2">Flood Risk</Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <Box
                      sx={{
                        width: 20,
                        height: 20,
                        backgroundColor: getRiskColor(riskData.flood_risk.risk_level),
                        borderRadius: '50%',
                        mr: 1
                      }}
                    />
                    <Typography variant="body2">
                      {getRiskLevelText(riskData.flood_risk.risk_level)} ({riskData.flood_risk.risk_score})
                    </Typography>
                  </Box>
                </Box>
                
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2">Heat Risk</Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <Box
                      sx={{
                        width: 20,
                        height: 20,
                        backgroundColor: getRiskColor(riskData.heat_risk.heat_risk_level),
                        borderRadius: '50%',
                        mr: 1
                      }}
                    />
                    <Typography variant="body2">
                      {getRiskLevelText(riskData.heat_risk.heat_risk_level)} ({riskData.heat_risk.heat_risk_score})
                    </Typography>
                  </Box>
                </Box>
                
                <Typography variant="subtitle2" sx={{ mb: 1 }}>
                  Overall Recommendation:
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {riskData.recommendation}
                </Typography>
              </CardContent>
            </Card>
          )}
        </Grid>

        {/* Map and Visualizations */}
        <Grid item xs={12} md={8}>
          {/* Interactive Map */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                <Map sx={{ mr: 1 }} />
                Risk Map
              </Typography>
              
              <Box sx={{ height: 400 }}>
                <MapContainer
                  center={[coordinates.lat, coordinates.lng]}
                  zoom={10}
                  style={{ height: '100%', width: '100%' }}
                >
                  <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  />
                  <Marker position={[coordinates.lat, coordinates.lng]}>
                    <Popup>
                      <strong>{location || 'Selected Location'}</strong><br />
                      Risk Assessment Point
                    </Popup>
                  </Marker>
                </MapContainer>
              </Box>
            </CardContent>
          </Card>

          {/* Risk Charts */}
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                    <TrendingUp sx={{ mr: 1 }} />
                    Risk Trends
                  </Typography>
                  <ResponsiveContainer width="100%" height={250}>
                    <LineChart data={riskTrendData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis domain={[0, 1]} />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="flood" stroke="#1976d2" name="Flood Risk" />
                      <Line type="monotone" dataKey="heat" stroke="#f44336" name="Heat Risk" />
                    </LineChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Risk Distribution
                  </Typography>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie
                        data={riskDistributionData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {riskDistributionData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Grid>

        {/* City Comparison */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                <Flood sx={{ mr: 1 }} />
                City Risk Comparison
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={cityRiskData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis domain={[0, 1]} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="flood" fill="#1976d2" name="Flood Risk" />
                  <Bar dataKey="heat" fill="#f44336" name="Heat Risk" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
}

export default RiskDashboard;
""",
        "src/App.js": """
import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import RiskDashboard from './components/RiskDashboard';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Routes>
          <Route path="/" element={<RiskDashboard />} />
        </Routes>
      </Router>
    </ThemeProvider>
  );
}

export default App;
""",
        "src/index.js": """
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
"""
    }
    
    # Create frontend files
    import os
    for filepath, content in frontend_files.items():
        full_path = os.path.join("frontend", filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        with open(full_path, 'w') as f:
            f.write(content)
        
        print(f"  ✅ Created {filepath}")
    
    print("\n🎨 FRONTEND INTEGRATION COMPLETE")
    print("🔧 Next steps:")
    print("   1. cd frontend")
    print("   2. npm install")
    print("   3. npm start")
    print("   4. Visit http://localhost:3000")

if __name__ == "__main__":
    # Verify system
    system_ok = verify_system()
    
    if system_ok:
        # Create frontend integration
        create_frontend_integration()
        print("\n🎉 CLIMERISK AI PLATFORM IS READY!")
        print("🚀 Backend: http://localhost:8000")
        print("🎨 Frontend: http://localhost:3000 (after npm start)")
    else:
        print("\n❌ Please fix system issues before proceeding")