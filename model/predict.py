import joblib
import pandas as pd
import numpy as np


class AQIPredictor:
    def __init__(self):
        self.model_location_time = joblib.load('model/model_location_time.pkl')
        self.model_full_aqi = joblib.load('model/model_full_aqi.pkl')
        self.imputation_models = joblib.load('model/imputation_models.pkl')
        
        self.location_time_features = ['location_lat', 'location_lon', 'hour', 'day_of_week', 'month']
        self.full_features = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2', 'location_lat', 'location_lon', 'hour', 'day_of_week', 'month']
        self.pollutants = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2']
    
    def get_aqi_category(self, aqi):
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
    
    def predict_from_location_time(self, lat, lon, hour, day_of_week, month):
        features = pd.DataFrame([[lat, lon, hour, day_of_week, month]], columns=self.location_time_features)
        aqi = self.model_location_time.predict(features)[0]
        return {
            'aqi': round(aqi, 2),
            'category': self.get_aqi_category(aqi)
        }
    
    def predict_from_pollutants(self, lat, lon, hour, day_of_week, month, pollutants):
        features = [
            pollutants.get('co', 0),
            pollutants.get('no2', 0),
            pollutants.get('o3', 0),
            pollutants.get('pm10', 0),
            pollutants.get('pm25', 0),
            pollutants.get('so2', 0),
            lat, lon, hour, day_of_week, month
        ]
        df = pd.DataFrame([features], columns=self.full_features)
        aqi = self.model_full_aqi.predict(df)[0]
        return {
            'aqi': round(aqi, 2),
            'category': self.get_aqi_category(aqi)
        }
    
    def impute_pollutant(self, target_pollutant, other_pollutants):
        model_data = self.imputation_models[target_pollutant]
        features = model_data['features']
        values = [other_pollutants.get(f, 0) for f in features]
        df = pd.DataFrame([values], columns=features)
        return model_data['model'].predict(df)[0]
    
    def impute_all_pollutants(self, available_pollutants):
        missing = [p for p in self.pollutants if p not in available_pollutants]
        imputed = dict(available_pollutants)
        
        for p in missing:
            imputed[p] = self.impute_pollutant(p, imputed)
        
        return imputed
    
    def predict_for_heatmap(self, lat, lon, hour, day_of_week, month, pollutants=None):
        if pollutants:
            return self.predict_from_pollutants(lat, lon, hour, day_of_week, month, pollutants)
        else:
            return self.predict_from_location_time(lat, lon, hour, day_of_week, month)


if __name__ == "__main__":
    predictor = AQIPredictor()
    
    print("="*50)
    print("TEST: Location + Time only")
    print("="*50)
    result = predictor.predict_from_location_time(28.7041, 77.1025, 12, 0, 1)
    print(f"Result: AQI = {result['aqi']}, Category = {result['category']}")
    
    print("\n" + "="*50)
    print("TEST: Full pollutant data")
    print("="*50)
    result = predictor.predict_from_pollutants(28.7041, 77.1025, 12, 0, 1, {
        'co': 0.5, 'no2': 25, 'o3': 20, 'pm10': 100, 'pm25': 50, 'so2': 5
    })
    print(f"Result: AQI = {result['aqi']}, Category = {result['category']}")
    
    print("\n" + "="*50)
    print("TEST: Pollutant imputation")
    print("="*50)
    imputed = predictor.impute_all_pollutants({'co': 0.5, 'no2': 25, 'pm10': 100})
    print(f"Imputed: {imputed}")
