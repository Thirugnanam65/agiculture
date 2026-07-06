# Smart Crop Yield Prediction System

A modern, visually attractive, and farmer-friendly AI-based web UI for crop yield prediction, profitability analysis, and farming insights.

## Features

- 🤖 AI-powered yield prediction using Random Forest
- 🌦 Live weather data integration (OpenWeatherMap API)
- 📊 Interactive dashboard with cards and charts
- 💰 Profit/loss analysis with color-coded indicators
- 🌱 Soil nutrient suggestions
- ⏳ Harvest time estimation
- 🔮 What-if simulation with real-time updates
- 📈 Feature importance and contribution charts
- 🎨 Modern UI with icons, gradients, and responsive design

## Installation

1. Ensure Python 3.7+ is installed
2. Install dependencies:
   ```
   pip install streamlit pandas numpy scikit-learn matplotlib requests
   ```

## APIs Used

- **OpenWeatherMap API**: For real-time weather data (temperature, humidity, rainfall)
- **ISRIC SoilGrids API**: For global soil properties and nutrient estimation based on location coordinates

## Setup

1. Get an API key from [OpenWeatherMap](https://openweathermap.org/api) and replace `your_openweathermap_api_key_here` in `app.py`
2. For demo purposes, the app uses mock weather and soil data if no API key is provided

## Usage

1. Train the model (if not already done):
   ```
   python train_model.py
   ```

2. Run the app:
   ```
   streamlit run app.py
   ```

3. Open http://localhost:8501 in your browser
4. Enter farming details and fetch live weather
5. Click "🚀 Predict Yield" for results
6. Explore charts and simulations

## Project Structure

- `app.py`: Main Streamlit application with modern UI
- `train_model.py`: AI model training script
- `weather_api.py`: Weather data fetching utility
- `data/crop_dataset.csv`: Training dataset
- `models/yield_model.pkl`: Saved AI model
- `README.md`: Documentation

## Supported Features

- Crops: Rice, Wheat, Maize
- Soil Types: Clay, Sandy, Loamy
- Live Weather: Temperature, Humidity, Rainfall
- Cost Analysis: Fertilizer, Labor, Water, Other
- Market Pricing: Per ton revenue calculation

## UI Highlights

- **Dashboard Layout**: Two-column design with input panel and results
- **Card-Based UI**: Styled containers with shadows and colors
- **Color Logic**: Green for profits, Red for losses, Yellow for warnings
- **Icons & Emojis**: Farmer-friendly visual indicators
- **Responsive Design**: Works on laptops and larger screens
- **Real-Time Updates**: Sliders update predictions instantly

## Troubleshooting

- **Weather Fetch Fails**: Check API key and location spelling
- **Model Not Found**: Ensure `models/yield_model.pkl` exists
- **Dependencies Missing**: Run `pip install` commands
- **Port Busy**: Change Streamlit port with `--server.port`

## Technologies

- Python, Streamlit, Scikit-learn
- Pandas, NumPy, Matplotlib
- OpenWeatherMap API, Requests

## Future Enhancements

- Mobile-responsive design
- Additional crops and regions
- Historical weather data
- Advanced AI models
- Export reports feature