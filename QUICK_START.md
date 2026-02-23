# ClimateRisk AI - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose installed
- Windows, macOS, or Linux operating system
- At least 4GB RAM available

### Quick Start (Windows)

1. **Start the application:**
   ```cmd
   start.bat
   ```

2. **Access the API:**
   - Open your browser to: http://localhost:8000/docs
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

3. **Test the API:**
   ```cmd
   python test_api.py
   ```

### Quick Start (Linux/macOS)

1. **Make the script executable:**
   ```bash
   chmod +x start.sh
   ```

2. **Start the application:**
   ```bash
   ./start.sh
   ```

3. **Access the API:**
   - Open your browser to: http://localhost:8000/docs

4. **Test the API:**
   ```bash
   python3 test_api.py
   ```

## 🧪 Sample API Usage

### 1. Get Risk Score for a Location
```bash
curl -X POST "http://localhost:8000/api/v1/risk/score" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946,
    "radius_km": 1.0
  }'
```

### 2. Create a New Location
```bash
curl -X POST "http://localhost:8000/api/v1/locations/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Property",
    "city": "Bangalore",
    "state": "Karnataka",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "elevation": 920.0
  }'
```

### 3. Get Nearby Locations
```bash
curl "http://localhost:8000/api/v1/locations/nearby/12.9716/77.5946?radius_km=2.0&limit=5"
```

## 🛠️ Development Commands

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f backend
```

### Access Database
```bash
docker-compose exec postgres psql -U climate_user -d climate_risk
```

### Clean Up (Remove All Data)
```bash
docker-compose down -v
```

## 📁 Project Structure
```
climate_ai/
├── backend/                 # FastAPI backend application
│   ├── app/                # Main application code
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Configuration and database
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   └── services/      # Business logic
│   ├── Dockerfile         # Backend Docker configuration
│   └── requirements.txt   # Python dependencies
├── docker-compose.yml     # Docker Compose configuration
├── init.sql              # Database initialization
├── start.bat             # Windows startup script
├── start.sh              # Linux/macOS startup script
└── test_api.py           # API test script
```

## 🔧 Configuration

### Environment Variables
The application uses the following environment variables (configured in docker-compose.yml):

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key
- `DEBUG`: Debug mode (True/False)

### Database Connection
- **Host**: localhost:5432
- **Database**: climate_risk
- **User**: climate_user
- **Password**: climate_password

## 🚨 Troubleshooting

### Common Issues

1. **Port already in use:**
   ```bash
   # Check what's using port 8000
   netstat -ano | findstr :8000
   
   # Kill the process
   taskkill /PID <process_id> /F
   ```

2. **Docker containers won't start:**
   ```bash
   # Check Docker logs
   docker-compose logs
   
   # Rebuild containers
   docker-compose down
   docker-compose up --build
   ```

3. **Database connection issues:**
   ```bash
   # Check if PostgreSQL is running
   docker-compose exec postgres pg_isready -U climate_user -d climate_risk
   ```

4. **API not responding:**
   ```bash
   # Check backend logs
   docker-compose logs backend
   
   # Restart backend service
   docker-compose restart backend
   ```

## 📚 API Documentation

Once the application is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **API Schema**: http://localhost:8000/redoc

## 🤝 Support

For issues and questions:
- Email: support@climaterisk.ai
- GitHub: [Repository URL]

## 📄 License

This project is licensed under the MIT License.