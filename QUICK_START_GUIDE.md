# 🚀 ClimateRisk AI - Quick Start Guide

## **Prerequisites**
- Python 3.8 or higher
- Access to the internet for API calls
- API keys for external services (optional, system works with mock data)

## **Installation**

1. **Clone or navigate to the project directory:**
```bash
cd e:\climate_ai
```

2. **Install dependencies:**
```bash
pip install -r backend/requirements.txt
```

3. **Set up environment variables:**
```bash
# Copy the example environment file
copy backend\.env.example backend\.env
```

4. **Add your API keys to `backend\.env`:**
- `OPENWEATHER_API_KEY` - Get from https://openweathermap.org/api
- `AQICN_API_KEY` - Get from https://aqicn.org/data-platform/token/
- `SENTINEL_HUB_CLIENT_ID` - Get from https://www.sentinel-hub.com/

## **Running the System**

### **Option 1: Run the Complete System**
```bash
python CLIMATE_RISK_AI_FINAL.py
```

### **Option 2: Test Individual Components**
```bash
# Test data integration only
python test_real_apis.py

# Test basic functionality  
python test_data_integration.py
```

## **Key Features in Action**

### **Real-time Risk Assessment**
The system will:
1. Fetch live weather data from OpenWeatherMap
2. Collect air quality information
3. Analyze infrastructure factors
4. Calculate comprehensive risk scores
5. Generate actionable recommendations

### **Automatic Fallback System**
- If APIs are unavailable, system seamlessly switches to mock data
- All functionality remains operational
- Users experience no interruption

## **Sample Output**
When you run the system, you'll see:
- Current weather conditions
- Risk assessment scores
- Environmental factor analysis
- Location-specific recommendations
- Professional risk assessment report

## **API Key Activation**
1. Register for free API keys at the respective provider websites
2. Add keys to your `.env` file
3. Restart the application
4. System will automatically use real data instead of mock data

## **Troubleshooting**

### **API Keys Not Working**
- Verify your API keys are correctly entered in `.env`
- Check that your API accounts are activated
- Some free-tier APIs have delayed activation

### **System Runs Slowly**
- First API calls may be slow due to authentication
- Subsequent calls will be faster
- Consider implementing caching for production use

### **Mock Data Always Used**
- This is normal for new API keys that aren't yet activated
- System will automatically switch to real data when APIs become available

## **Customization**

### **Add New Locations**
Modify the coordinates in the main function:
```python
# Example: Mumbai
latitude = 19.0760
longitude = 72.8777
```

### **Adjust Risk Weights**
Modify the risk calculation in the `calculate_risk_assessment` method to change how different factors contribute to the overall risk score.

## **Production Deployment**

1. **Environment**: Deploy with proper environment variables
2. **Monitoring**: Enable logging for production monitoring
3. **Scaling**: System is designed to handle concurrent requests
4. **Security**: Ensure API keys are stored securely in production

## **Files Created During Operation**
- `sample_climate_risk_report.json` - Latest risk assessment
- `climate_data_sample.json` - Raw data sample
- `full_climate_data.json` - Complete data structure

---

**Ready to use? Simply run:** `python CLIMATE_RISK_AI_FINAL.py` 

*ClimateRisk AI - Making Environmental Intelligence Accessible*