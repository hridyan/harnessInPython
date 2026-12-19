import requests

url = "https://api.open-meteo.com/v1/forecast"

# WMO weather codes returned by Open-Meteo -> plain words
WEATHER_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "freezing fog",
    51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    56: "light freezing drizzle", 57: "freezing drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain",
    66: "light freezing rain", 67: "freezing rain",
    71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow grains",
    80: "light showers", 81: "showers", 82: "violent showers",
    85: "light snow showers", 86: "snow showers",
    95: "thunderstorm", 96: "thunderstorm with light hail", 99: "thunderstorm with heavy hail",
}


def get_weather(latitude: float, longitude: float):
    passed_params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m",
        "timezone": "auto",   # report time in the location's local time
    }
    resp = requests.get(url, params=passed_params, timeout=10)
    if resp.status_code != 200:
        return f"Weather lookup failed with error: HTTP {resp.status_code}"

    data = resp.json()
    current = data.get("current")
    if not current:
        return f"No weather data found for ({latitude}, {longitude})"
    units = data.get("current_units", {})

    code = current.get("weather_code")
    return {
        "local_time": current.get("time"),
        "conditions": WEATHER_CODES.get(code, f"unknown (WMO code {code})"),
        "temperature": f"{current.get('temperature_2m')} {units.get('temperature_2m', '')}".strip(),
        "feels_like": f"{current.get('apparent_temperature')} {units.get('apparent_temperature', '')}".strip(),
        "humidity": f"{current.get('relative_humidity_2m')} {units.get('relative_humidity_2m', '')}".strip(),
        "wind_speed": f"{current.get('wind_speed_10m')} {units.get('wind_speed_10m', '')}".strip(),
    }


weather_decl = {"type": "function", "name": "get_weather",
             "description": "Always use this to find a location's weather. Always call geocode tool to get coordinates, Never use coordinates from memory",
             "parameters": {"type": "object",
                            "properties": {"latitude": {"type": "number"}, "longitude":{"type": "number"}},
                            "required": ["latitude", "longitude"]}}
