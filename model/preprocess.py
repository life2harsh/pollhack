import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib
import os


def preprocess_data(input_path="processed_aqi_data.csv", output_path="data/processed/delhi_aqi_clean.csv"):
    print(f"Loading data from {input_path}...")
    df = pd.read_csv(input_path)
    
    print(f"Original data shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values(['location_name', 'timestamp']).reset_index(drop=True)
    
    numerical_cols = ['co', 'no2', 'o3', 'pm10', 'pm25', 'so2']
    for col in numerical_cols:
        if col in df.columns:
            df[col] = df[col].ffill().bfill()
    
    df['pm25_lag1'] = df.groupby('location_name')['pm25'].shift(1)
    df['pm25_lag24'] = df.groupby('location_name')['pm25'].shift(24)
    
    df['pm25_lag1'] = df['pm25_lag1'].fillna(df['pm25'])
    df['pm25_lag24'] = df['pm25_lag24'].fillna(df['pm25'])
    
    print(f"Data shape after adding features: {df.shape}")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Saved processed data to {output_path}")
    
    print(f"\nProcessed data sample:")
    print(df[['location_name', 'pm25', 'aqi', 'hour']].head())
    
    return df


if __name__ == "__main__":
    preprocess_data()
