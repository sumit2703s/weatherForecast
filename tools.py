from typing import Any
import httpx
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Constants
OPENWEATHER_API_BASE = "https://api.openweathermap.org/data/2.5"
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# Validate API key
if not OPENWEATHER_API_KEY:
    raise ValueError("OPENWEATHER_API_KEY not found! Please check your .env file.")


async def make_openweather_request(url: str) -> dict[str, Any] | None:
    """Make a request to OpenWeatherMap API."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


async def get_forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for any location worldwide.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    url = f"{OPENWEATHER_API_BASE}/forecast?lat={latitude}&lon={longitude}&appid={OPENWEATHER_API_KEY}&units=metric"
    data = await make_openweather_request(url)

    if not data or "list" not in data:
        return "Unable to fetch forecast data for this location."

    # Format OpenWeatherMap forecast
    forecasts = []
    for i, item in enumerate(data["list"][:8]):  # Next 24 hours (8 x 3-hour periods)
        forecast = f"""
{item['dt_txt']}:
Temperature: {item['main']['temp']}°C (feels like {item['main']['feels_like']}°C)
Weather: {item['weather'][0]['description']}
Humidity: {item['main']['humidity']}%
Wind: {item['wind']['speed']} m/s
"""
        forecasts.append(forecast)

    return "\n---\n".join(forecasts)


async def get_current_weather(city: str, country_code: str = "") -> str:
    """Get current weather for a city (worldwide support).

    Args:
        city: City name (e.g., "Mumbai", "New York", "Tokyo")
        country_code: Optional 2-letter country code (e.g., "IN", "US", "JP")
    """
    location = f"{city},{country_code}" if country_code else city
    url = f"{OPENWEATHER_API_BASE}/weather?q={location}&appid={OPENWEATHER_API_KEY}&units=metric"

    data = await make_openweather_request(url)

    if not data:
        return f"Unable to fetch weather data for {city}."

    weather = f"""
Weather in {data['name']}, {data['sys']['country']}:
Temperature: {data['main']['temp']}°C (feels like {data['main']['feels_like']}°C)
Condition: {data['weather'][0]['description']}
Humidity: {data['main']['humidity']}%
Wind Speed: {data['wind']['speed']} m/s
Pressure: {data['main']['pressure']} hPa
"""
    return weather


async def get_air_quality(latitude: float, longitude: float) -> str:
    """Get air quality index for a location (worldwide).

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={latitude}&lon={longitude}&appid={OPENWEATHER_API_KEY}"
    data = await make_openweather_request(url)

    if not data or "list" not in data:
        return "Unable to fetch air quality data."

    aqi = data["list"][0]["main"]["aqi"]
    components = data["list"][0]["components"]

    aqi_levels = {
        1: "Good",
        2: "Fair",
        3: "Moderate",
        4: "Poor",
        5: "Very Poor"
    }

    result = f"""
Air Quality Index: {aqi} - {aqi_levels.get(aqi, 'Unknown')}

Pollutant Levels:
- CO (Carbon Monoxide): {components.get('co', 'N/A')} μg/m³
- NO₂ (Nitrogen Dioxide): {components.get('no2', 'N/A')} μg/m³
- O₃ (Ozone): {components.get('o3', 'N/A')} μg/m³
- PM2.5 (Fine Particles): {components.get('pm2_5', 'N/A')} μg/m³
- PM10 (Coarse Particles): {components.get('pm10', 'N/A')} μg/m³
"""

    if aqi >= 4:
        result += "\n WARNING: Poor air quality. Limit outdoor activities, especially for sensitive groups."

    return result