from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import joblib
import pandas as pd
import numpy as np

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model_location_time = joblib.load('model/model_location_time.pkl')
model_full_aqi = joblib.load('model/model_full_aqi.pkl')
imputation_models = joblib.load('model/imputation_models.pkl')

location_time_features = ['location_lat', 'location_lon', 'hour', 'day_of_week', 'month']
full_features = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2', 'location_lat', 'location_lon', 'hour', 'day_of_week', 'month']
pollutants = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2']

def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 200:
        return "Moderate"
    elif aqi <= 300:
        return "Poor"
    elif aqi <= 400:
        return "Very Poor"
    else:
        return "Severe"

def get_risk_level(aqi, sensitivity):
    if sensitivity == "very_sensitive":
        if aqi > 100:
            return "High"
        elif aqi > 50:
            return "Moderate"
        else:
            return "Low"
    elif sensitivity == "sensitive":
        if aqi > 150:
            return "High"
        elif aqi > 100:
            return "Moderate"
        else:
            return "Low"
    else:
        if aqi > 200:
            return "High"
        elif aqi > 100:
            return "Moderate"
        else:
            return "Low"

def get_recommendation(aqi, risk_level):
    if aqi > 400:
        return "Stay indoors. Use air purifier. Wear N95 mask if going out."
    elif aqi > 300:
        return "Avoid outdoor activities. Wear N95 mask outdoors."
    elif aqi > 200:
        return "Limit outdoor exercise. Wear mask outdoors."
    elif aqi > 100:
        return "Moderate air quality. Sensitive individuals should limit prolonged outdoor activities."
    elif aqi > 50:
        return "Air quality is acceptable. Good for outdoor activities."
    else:
        return "Excellent air quality. Safe for all outdoor activities."

class PredictRequest(BaseModel):
    latitude: float
    longitude: float
    hour: int
    pm25: float = None
    pm10: float = None
    no2: float = None
    co: float = None
    o3: float = None
    so2: float = None
    age: int = 25
    sensitivity: str = "normal"

@app.get("/")
def root():
    return {"message": "AirSense Delhi API", "version": "1.0"}

@app.post("/predict")
def predict(req: PredictRequest):
    available_pollutants = {}
    if req.pm25 is not None:
        available_pollutants['pm25'] = req.pm25
    if req.pm10 is not None:
        available_pollutants['pm10'] = req.pm10
    if req.no2 is not None:
        available_pollutants['no2'] = req.no2
    if req.co is not None:
        available_pollutants['co'] = req.co
    if req.o3 is not None:
        available_pollutants['o3'] = req.o3
    if req.so2 is not None:
        available_pollutants['so2'] = req.so2
    
    now = datetime.now()
    day_of_week = now.weekday()
    month = now.month
    
    if len(available_pollutants) >= 3:
        for p in pollutants:
            if p not in available_pollutants:
                model_data = imputation_models[p]
                features = model_data['features']
                values = [available_pollutants.get(f, 0) for f in features]
                df = pd.DataFrame([values], columns=features)
                available_pollutants[p] = model_data['model'].predict(df)[0]
        
        features = [
            available_pollutants.get('co', 0),
            available_pollutants.get('no2', 0),
            available_pollutants.get('o3', 0),
            available_pollutants.get('pm10', 0),
            available_pollutants.get('pm25', 0),
            available_pollutants.get('so2', 0),
            req.latitude, req.longitude, req.hour, day_of_week, month
        ]
        df = pd.DataFrame([features], columns=full_features)
        predicted_aqi = model_full_aqi.predict(df)[0]
    else:
        features = pd.DataFrame([[req.latitude, req.longitude, req.hour, day_of_week, month]], 
                               columns=location_time_features)
        predicted_aqi = model_location_time.predict(features)[0]
    
    predicted_aqi = round(float(predicted_aqi), 2)
    category = get_aqi_category(predicted_aqi)
    risk_level = get_risk_level(predicted_aqi, req.sensitivity)
    recommendation = get_recommendation(predicted_aqi, risk_level)
    
    return {
        "predicted_aqi": predicted_aqi,
        "aqi_category": category,
        "risk_level": risk_level,
        "recommendation": recommendation
    }

@app.get("/heatmap-data")
def heatmap_data():
    locations = [
        {"name": "Delhi", "lat": 28.7041, "lon": 77.1025},
        {"name": "Faridabad", "lat": 28.4089, "lon": 77.3178},
        {"name": "Ghaziabad", "lat": 28.6692, "lon": 77.4538},
        {"name": "Gurgaon", "lat": 28.4595, "lon": 77.0266},
        {"name": "Noida", "lat": 28.5355, "lon": 77.391},
    ]
    
    now = datetime.now()
    hour = now.hour
    day_of_week = now.weekday()
    month = now.month
    
    data = []
    for loc in locations:
        features = pd.DataFrame([[loc['lat'], loc['lon'], hour, day_of_week, month]], 
                               columns=location_time_features)
        aqi = model_location_time.predict(features)[0]
        data.append({
            "lat": loc['lat'],
            "lng": loc['lon'],
            "aqi": round(float(aqi), 2),
            "location_name": loc['name']
        })
    
    return data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
