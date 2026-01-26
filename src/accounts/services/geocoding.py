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

def get_city_by_coordinates(lat: float, lon: float, *, timeout: float = 10.0) -> GeoResult | None:
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={
                "format": "jsonv2",
                "lat": lat,
                "lon": lon,
                "zoom": 10,
                "addressdetails": 1,
                "accept-language": "en",
            },
            headers={
                "User-Agent": "weather-dashboard/0.1",
                "Accept-Language": "en",
            },
            timeout=timeout,
        )
        response.raise_for_status()

        data = response.json()
        address = data.get("address") or {}
        city = (
            address.get("city")
            or address.get("town")
            or address.get("village")
            or address.get("hamlet")
        )
        country = address.get("country") or ""

        if not city:
            return None

        return GeoResult(
            latitude=float(lat),
            longitude=float(lon),
            city=str(city),
            country=str(country),
        )
    except (requests.RequestException, ValueError, KeyError):
        return None
    