import requests
import random

def is_valid_api_key(api_key):
    """Check if the API key looks like a valid OpenWeatherMap key (32 hex characters)"""
    import re
    if not api_key or api_key == "your_openweathermap_api_key_here":
        return False
    return bool(re.match(r"^[a-fA-F0-0-9]{32}$", api_key.strip()))

def get_weather_data(location, api_key):
    """
    Fetch current weather data from OpenWeatherMap API ONLY.
    Returns default values if API key is invalid or call fails.
    """
    location = location.strip() if location else "Coimbatore"
    
    # Default values
    def_temp, def_hum, def_rain, def_name = 28.0, 65.0, 10.0, location
    
    if not api_key or api_key == "your_openweathermap_api_key_here":
        return def_temp, def_hum, def_rain, def_name

    try:
        from urllib.parse import quote
        encoded = quote(location)
        url = f"http://api.openweathermap.org/data/2.5/weather?q={encoded}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            temp = data['main']['temp']
            hum = data['main']['humidity']
            rain = 0
            if 'rain' in data:
                rain = data['rain'].get('1h', data['rain'].get('3h', 0))
            if rain == 0 and 'weather' in data:
                weather_main = data['weather'][0]['main'].lower()
                if 'rain' in weather_main or 'drizzle' in weather_main:
                    rain = round(random.uniform(5, 15), 1)  # Minimal estimation for rainy weather
            
            name = data.get('name', location)
            country = data.get('sys', {}).get('country', '')
            location_name = f"{name}, {country}" if country else name

            return round(temp, 1), hum, round(rain, 1), location_name
        return def_temp, def_hum, def_rain, def_name
    except:
        return def_temp, def_hum, def_rain, def_name

def get_soil_nutrients(location, api_key, temp, hum, rain):
    """
    Fetch live soil data from ISRIC SoilGrids API based on live coordinates.
    """
    if not api_key or api_key == "your_openweathermap_api_key_here":
        return None, None, None

    try:
        # First get coordinates from OpenWeatherMap
        weather_url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
        response = requests.get(weather_url)
        if response.status_code == 200:
            weather_data = response.json()
            lat = weather_data['coord']['lat']
            lon = weather_data['coord']['lon']

            # Use SoilGrids API to get soil properties
            soil_url = f"https://rest.isric.org/soilgrids/v2.0/properties/query?lon={lon}&lat={lat}&property=clay&property=sand&property=silt&depth=0-5cm&value=mean"
            soil_response = requests.get(soil_url)
            if soil_response.status_code == 200:
                soil_data = soil_response.json()
                clay_content = soil_data['properties']['layers'][0]['depths'][0]['values']['mean'] / 1000 
                
                # Dynamic base levels from soil properties
                base_n = 40 + clay_content * 20 
                base_p = 25 + clay_content * 15
                base_k = 35 + clay_content * 10

                # Weather adjustments
                n_adjust = (rain / 50) * 10 - (temp / 30) * 5
                p_adjust = (hum / 100) * 5 - (temp / 30) * 3
                k_adjust = (rain / 50) * 8 + (temp / 30) * 2

                n = max(20, min(80, base_n + n_adjust))
                p = max(15, min(50, base_p + p_adjust))
                k = max(20, min(60, base_k + k_adjust))

                return round(n, 1), round(p, 1), round(k, 1)
        return None, None, None
    except:
        return None, None, None