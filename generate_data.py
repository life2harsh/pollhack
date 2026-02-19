import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

locations = [
    ("Dwarka", 28.5921, 77.0465),
    ("Connaught Place", 28.6315, 77.2197),
    ("Karol Bagh", 28.6517, 77.1893),
    ("Saket", 28.5241, 77.2285),
    ("Rohini", 28.7407, 77.0823),
    ("Mayur Vihar", 28.6089, 77.3140),
    ("Lajpat Nagar", 28.5661, 77.2391),
    ("Paharganj", 28.6428, 77.2194),
    ("Okhla", 28.5443, 77.2716),
    ("Vasant Kunj", 28.5176, 77.1606),
]

def generate_aqi_data(num_rows=200):
    data = []
    base_date = datetime(2025, 1, 1, 0, 0, 0)
    
    for _ in range(num_rows):
        location_name, lat, lng = locations[np.random.randint(0, len(locations))]
        
        hour = np.random.randint(0, 24)
        
        if 6 <= hour <= 10:
            pm25_base = np.random.uniform(150, 300)
        elif 18 <= hour <= 22:
            pm25_base = np.random.uniform(200, 400)
        else:
            pm25_base = np.random.uniform(80, 180)
        
        month = (base_date.month - 1) % 12 + 1
        if month in [11, 12, 1, 2]:
            pm25_base *= 1.5
        
        pm25 = pm25_base + np.random.uniform(-30, 30)
        pm10 = pm25 * np.random.uniform(1.5, 2.2)
        no2 = np.random.uniform(20, 80)
        co = np.random.uniform(0.5, 3.0)
        
        if 6 <= hour <= 17:
            temp_base = np.random.uniform(15, 25)
        else:
            temp_base = np.random.uniform(10, 18)
        
        temperature = temp_base + np.random.uniform(-3, 3)
        humidity = np.random.uniform(40, 75)
        wind_speed = np.random.uniform(0.5, 5.0)
        
        timestamp = base_date + timedelta(hours=np.random.randint(0, 720))
        
        data.append({
            "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "location": location_name,
            "latitude": lat + np.random.uniform(-0.02, 0.02),
            "longitude": lng + np.random.uniform(-0.02, 0.02),
            "pm25": round(pm25, 2),
            "pm10": round(pm10, 2),
            "no2": round(no2, 2),
            "co": round(co, 2),
            "temperature": round(temperature, 1),
            "humidity": round(humidity, 1),
            "wind_speed": round(wind_speed, 2)
        })
    
    df = pd.DataFrame(data)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df

if __name__ == "__main__":
    print("Generating Delhi AQI sample data...")
    df = generate_aqi_data(200)
    df.to_csv("data/raw/delhi_aqi.csv", index=False)
    print(f"Created data/raw/delhi_aqi.csv with {len(df)} rows")
    print("\nSample data:")
    print(df.head(10))
