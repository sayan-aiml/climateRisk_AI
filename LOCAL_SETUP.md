# ClimateRisk AI - Local Development Setup (No Docker Required)

## 🚀 Quick Local Setup

### Prerequisites
- Python 3.9+
- PostgreSQL with PostGIS extension
- GDAL library

### Setup Steps

1. **Install Python dependencies:**
   ```cmd
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL:**
   ```sql
   -- Create database
   CREATE DATABASE climate_risk;
   
   -- Connect to database and run init.sql
   \c climate_risk
   -- Run the contents of init.sql file
   ```

3. **Create .env file in backend directory:**
   ```env
   DATABASE_URL=postgresql://your_username:your_password@localhost:5432/climate_risk
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ```

4. **Run the application:**
   ```cmd
   cd backend
   python app/main.py
   ```

5. **Access the API:**
   - Open browser to: http://localhost:8000/docs

## 🧪 Testing without Docker

If you don't have PostgreSQL set up, you can still test the core functionality:

1. **Install SQLite version (for testing only):**
   ```cmd
   pip install aiosqlite
   ```

2. **Modify database.py to use SQLite:**
   ```python
   # In app/core/database.py, replace the engine creation with:
   engine = create_engine(
       "sqlite:///./climate_risk.db",
       connect_args={"check_same_thread": False}
   )
   ```

3. **Run the application:**
   ```cmd
   python app/main.py
   ```

## 📦 Alternative: Use Docker Desktop

If you prefer Docker:

1. **Install Docker Desktop** from https://www.docker.com/products/docker-desktop
2. **Start Docker Desktop**
3. **Run the startup script:**
   ```cmd
   start.bat
   ```

## 🔧 Troubleshooting

### Python Issues
```cmd
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### Database Issues
```cmd
# Install PostgreSQL on Windows
# Download from: https://www.postgresql.org/download/windows/

# Install PostGIS extension
# Use StackBuilder or install via package manager
```

### GDAL Issues (Windows)
```cmd
# Install GDAL using conda (easiest method)
conda install -c conda-forge gdal

# Or install pre-compiled wheels
pip install --find-links https://www.lfd.uci.edu/~gohlke/pythonlibs/ GDAL
```

## 🚀 Next Steps

Once running, you can:
1. Test the API endpoints
2. Add more locations
3. Generate risk assessments
4. Explore the interactive documentation