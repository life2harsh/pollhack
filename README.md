# AirSense Delhi

## Setup

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Train Models (optional - models already trained)
```bash
python model/preprocess.py
python model/train.py
```

### 3. Run Backend
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 5000
```
Backend runs at http://localhost:5000

### 4. Run Frontend
```bash
cd frontend
npm install
npm start
```
Frontend runs at http://localhost:3000

## API Endpoints

- GET `/` - Health check
- GET `/heatmap-data` - Returns AQI data for 5 Delhi NCR locations
- POST `/predict` - Predict AQI for a location

Example POST `/predict` body:
```json
{
  "latitude": 28.7041,
  "longitude": 77.1025,
  "hour": 12,
  "pm25": 50,
  "pm10": 100,
  "no2": 25,
  "age": 25,
  "sensitivity": "normal"
}
```

## Models

- `model/model_location_time.pkl` - AQI from location + time (R2: 0.66)
- `model/model_full_aqi.pkl` - AQI from all pollutant data (R2: 0.9999)
- `model/imputation_models.pkl` - Fill missing pollutants from available ones
