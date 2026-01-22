from __future__ import annotations
from typing import TypedDict
import requests

class GeoResult(TypedDict):
    latitude: float
    longitude: float
    city: str
    country: str

def geocode_city(city_name: str, *, timeout: float = 10.0) -> GeoResult | None:
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city_name,
            "count": 1,
            "language": "en",
            "format": "json",
        },
        timeout=timeout,
    )
    response.raise_for_status()

    data = response.json()
    results = data.get("results") or []
    if not results:
        return None

    result = results[0]
    return GeoResult(
        latitude=float(result["latitude"]),
        longitude=float(result["longitude"]),
        city=result.get("name", city_name),
        country=result.get("country", ""),
    )