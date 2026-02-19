# AirSense Delhi - ML Pipeline

## Quick Start for Team Member

### Prerequisites
- Python 3.10 or higher
- No GPU required (runs on CPU)

### Step 1: Install Dependencies
```bash
cd airsense-delhi
pip install -r model/requirements.txt
```

### Step 2: Run the Pipeline
```bash
# Generate sample data (if not already generated)
python generate_data.py

# Step 1: Preprocess data
python model/preprocess.py

# Step 2: Train model
python model/train.py
```

### Expected Output
After running `python model/train.py`, you should see:
- Training RMSE
- Test RMSE, MAE, and R² score
- Feature importance list
- "Model saved to model/model.pkl"

### Files Created
- `data/raw/delhi_aqi.csv` - Raw sample data
- `data/processed/delhi_aqi_clean.csv` - Cleaned data with features
- `model/model.pkl` - Trained XGBoost model
- `model/scaler.pkl` - StandardScaler for normalization

### Troubleshooting
If you get memory errors, reduce n_estimators in train.py:
```python
model = xgb.XGBRegressor(
    n_estimators=100,  # Reduced from 200
    ...
)
```
