
import requests
from requests.structures import CaseInsensitiveDict


def geocode(city:str):
    resp=requests.get("https://geocoding-api.open-meteo.com/v1/search",
                      params={"name":city, "count":2},
                      timeout=10)
    if resp.status_code != 200:
        return f"Geocoding failed with error: HTTP {resp.status_code}"
    data = resp.json()
    results=data.get("results",[])
    if not results:
        return "Could not find the location, check spelling"
    first = results[0]
    return {
            'name': first['name'],
            'country': first['country'],
            'latitude': first['latitude'], 
            'longitude':first['longitude']
    }

geocode_decl = {"type": "function", "name": "geocode",
             "description": "Look up a place's coordinates and country. Always use this for coordinates; never give coordinates from memory.",
             "parameters": {"type": "object",
                            "properties": {"city": {"type": "string"}},
                            "required": ["city"]}}
