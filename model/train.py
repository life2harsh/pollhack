import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os


def train_xgboost(X_train, X_test, y_train, y_test, name):
    print(f"\nTraining {name}...")
    model = xgb.XGBRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=6,
        random_state=42,
        n_jobs=-1,
        verbosity=0
    )
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"  RMSE: {rmse:.4f}, MAE: {mae:.4f}, R2: {r2:.4f}")
    return model, {'rmse': rmse, 'r2': r2, 'mae': mae}


def train_all_models(data_path="data/processed/delhi_aqi_clean.csv"):
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    print(f"Data shape: {df.shape}")
    
    os.makedirs('model', exist_ok=True)
    models = {}
    
    print("\n" + "="*60)
    print("MODEL 1: Location + Time -> AQI (for heatmap without sensors)")
    print("="*60)
    location_time_features = ['location_lat', 'location_lon', 'hour', 'day_of_week', 'month']
    X = df[location_time_features]
    y = df['aqi']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model, metrics = train_xgboost(X_train, X_test, y_train, y_test, "Location+Time to AQI")
    models['location_time_aqi'] = {'model': model, 'features': location_time_features, 'metrics': metrics}
    joblib.dump(model, 'model/model_location_time.pkl')
    
    print("\n" + "="*60)
    print("MODEL 2: All Features -> AQI (full prediction with sensor data)")
    print("="*60)
    all_features = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2', 'location_lat', 'location_lon', 'hour', 'day_of_week', 'month']
    X = df[all_features]
    y = df['aqi']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model, metrics = train_xgboost(X_train, X_test, y_train, y_test, "All Features to AQI")
    models['full_aqi'] = {'model': model, 'features': all_features, 'metrics': metrics}
    joblib.dump(model, 'model/model_full_aqi.pkl')
    
    print("\n" + "="*60)
    print("MODEL 3: Pollutant Imputation Models")
    print("="*60)
    pollutants = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2']
    other_pollutants = {p: [x for x in pollutants if x != p] for p in pollutants}
    
    imputation_models = {}
    for target_pollutant in pollutants:
        print(f"\n  Predicting {target_pollutant} from other pollutants...")
        X = df[other_pollutants[target_pollutant]]
        y = df[target_pollutant]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model, metrics = train_xgboost(X_train, X_test, y_train, y_test, f"{target_pollutant} imputation")
        imputation_models[target_pollutant] = {'model': model, 'features': other_pollutants[target_pollutant], 'metrics': metrics}
    
    joblib.dump(imputation_models, 'model/imputation_models.pkl')
    
    print("\n" + "="*60)
    print("ALL MODELS SAVED")
    print("="*60)
    print("  model/model_location_time.pkl     - AQI from location+time only")
    print("  model/model_full_aqi.pkl          - AQI from all pollutant data")
    print("  model/imputation_models.pkl        - Pollutant imputation models")
    
    return models


if __name__ == "__main__":
    train_all_models()
