import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet';
import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
import axios from 'axios';
import 'leaflet/dist/leaflet.css';
import './App.css';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const API_URL = 'http://localhost:5000';

function App() {
  const [heatmapData, setHeatmapData] = useState([]);
  const [formData, setFormData] = useState({
    latitude: 28.7041,
    longitude: 77.1025,
    age: 25,
    sensitivity: 'normal',
    pm25: '',
    pm10: '',
    no2: '',
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [useLocation, setUseLocation] = useState(false);

  useEffect(() => {
    fetchHeatmapData();
  }, []);

  const fetchHeatmapData = async () => {
    try {
      const res = await axios.get(`${API_URL}/heatmap-data`);
      setHeatmapData(res.data);
    } catch (err) {
      console.error('Failed to fetch heatmap data:', err);
    }
  };

  const getCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition((pos) => {
        setFormData(prev => ({
          ...prev,
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude
        }));
        setUseLocation(true);
      });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = {
        latitude: parseFloat(formData.latitude),
        longitude: parseFloat(formData.longitude),
        hour: new Date().getHours(),
        age: parseInt(formData.age),
        sensitivity: formData.sensitivity,
      };
      
      if (formData.pm25) payload.pm25 = parseFloat(formData.pm25);
      if (formData.pm10) payload.pm10 = parseFloat(formData.pm10);
      if (formData.no2) payload.no2 = parseFloat(formData.no2);

      const res = await axios.post(`${API_URL}/predict`, payload);
      setResult(res.data);
    } catch (err) {
      console.error('Prediction failed:', err);
    }
    setLoading(false);
  };

  const getAqiColor = (aqi) => {
    if (aqi <= 50) return '#00e400';
    if (aqi <= 100) return '#ffff00';
    if (aqi <= 200) return '#ff7e00';
    if (aqi <= 300) return '#ff0000';
    if (aqi <= 400) return '#8f3f97';
    return '#7e0023';
  };

  const mockTrendData = {
    labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'],
    datasets: [
      {
        label: 'AQI Trend',
        data: result ? [
          Math.max(0, result.predicted_aqi - 30),
          Math.max(0, result.predicted_aqi - 20),
          result.predicted_aqi + 10,
          result.predicted_aqi,
          result.predicted_aqi + 15,
          result.predicted_aqi - 10
        ] : [150, 180, 220, 200, 210, 190],
        borderColor: '#00ff88',
        backgroundColor: 'rgba(0, 255, 136, 0.1)',
        tension: 0.4,
      },
    ],
  };

  return (
    <div className="app">
      <header className="header">
        <h1>AirSense Delhi</h1>
        <p>AI-Powered Air Quality Intelligence</p>
      </header>

      <div className="main-content">
        <div className="sidebar">
          <form onSubmit={handleSubmit} className="prediction-form">
            <h2>Check Air Quality</h2>
            
            <div className="form-group">
              <label>Location</label>
              <button type="button" onClick={getCurrentLocation} className="btn-location">
                📍 Use My Location
              </button>
              <div className="coords-input">
                <input
                  type="number"
                  step="any"
                  placeholder="Latitude"
                  value={formData.latitude}
                  onChange={(e) => setFormData({...formData, latitude: e.target.value})}
                />
                <input
                  type="number"
                  step="any"
                  placeholder="Longitude"
                  value={formData.longitude}
                  onChange={(e) => setFormData({...formData, longitude: e.target.value})}
                />
              </div>
            </div>

            <div className="form-group">
              <label>Age</label>
              <input
                type="number"
                value={formData.age}
                onChange={(e) => setFormData({...formData, age: e.target.value})}
              />
            </div>

            <div className="form-group">
              <label>Sensitivity</label>
              <select
                value={formData.sensitivity}
                onChange={(e) => setFormData({...formData, sensitivity: e.target.value})}
              >
                <option value="normal">Normal</option>
                <option value="sensitive">Sensitive</option>
                <option value="very_sensitive">Very Sensitive</option>
              </select>
            </div>

            <div className="form-group">
              <label>Pollutant Levels (optional)</label>
              <input
                type="number"
                step="any"
                placeholder="PM2.5"
                value={formData.pm25}
                onChange={(e) => setFormData({...formData, pm25: e.target.value})}
              />
              <input
                type="number"
                step="any"
                placeholder="PM10"
                value={formData.pm10}
                onChange={(e) => setFormData({...formData, pm10: e.target.value})}
              />
              <input
                type="number"
                step="any"
                placeholder="NO2"
                value={formData.no2}
                onChange={(e) => setFormData({...formData, no2: e.target.value})}
              />
            </div>

            <button type="submit" className="btn-submit" disabled={loading}>
              {loading ? 'Analyzing...' : 'Get Prediction'}
            </button>
          </form>

          {result && (
            <div className="result-card">
              <div className="aqi-display" style={{borderColor: getAqiColor(result.predicted_aqi)}}>
                <span className="aqi-value">{result.predicted_aqi}</span>
                <span className="aqi-label">AQI</span>
              </div>
              <div className="result-details">
                <span className="badge" style={{backgroundColor: getAqiColor(result.predicted_aqi)}}>
                  {result.aqi_category}
                </span>
                <p><strong>Risk Level:</strong> {result.risk_level}</p>
                <p className="recommendation">{result.recommendation}</p>
              </div>
            </div>
          )}
        </div>

        <div className="map-section">
          <MapContainer center={[28.6139, 77.2090]} zoom={11} className="map">
            <TileLayer
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              attribution='&copy; OpenStreetMap'
            />
            {heatmapData.map((point, idx) => (
              <CircleMarker
                key={idx}
                center={[point.lat, point.lng]}
                radius={15}
                pathOptions={{
                  color: getAqiColor(point.aqi),
                  fillColor: getAqiColor(point.aqi),
                  fillOpacity: 0.7
                }}
              >
                <Popup>
                  <strong>{point.location_name}</strong><br />
                  AQI: {point.aqi}
                </Popup>
              </CircleMarker>
            ))}
          </MapContainer>

          {result && (
            <div className="chart-section">
              <h3>24-Hour AQI Trend</h3>
              <Line data={mockTrendData} options={{
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                  y: { grid: { color: '#333' }, ticks: { color: '#888' } },
                  x: { grid: { color: '#333' }, ticks: { color: '#888' } }
                }
              }} />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
