from __future__ import annotations

from typing import TypedDict

import requests


class CurrentWeather(TypedDict):
    temperature: int
    feels_like: int
    humidity: int
    description: str
    icon: str
    wind_speed: int
    pressure: int
    weather_code: int


WEATHER_CODES: dict[int, tuple[str, str]] = {
    0: ("Clear sky", "sunny"),
    1: ("Mainly clear", "sunny"),
    2: ("Partly cloudy", "cloudy"),
    3: ("Overcast", "cloudy"),
    45: ("Foggy", "fog"),
    48: ("Depositing rime fog", "fog"),
    51: ("Light drizzle", "drizzle"),
    53: ("Moderate drizzle", "drizzle"),
    55: ("Dense drizzle", "drizzle"),
    61: ("Slight rain", "rain"),
    63: ("Moderate rain", "rain"),
    65: ("Heavy rain", "rain"),
    71: ("Slight snow", "snow"),
    73: ("Moderate snow", "snow"),
    75: ("Heavy snow", "snow"),
    77: ("Snow grains", "snow"),
    80: ("Slight rain showers", "rain"),
    81: ("Moderate rain showers", "rain"),
    82: ("Violent rain showers", "rain"),
    85: ("Slight snow showers", "snow"),
    86: ("Heavy snow showers", "snow"),
    95: ("Thunderstorm", "storm"),
    96: ("Thunderstorm with slight hail", "storm"),
    99: ("Thunderstorm with heavy hail", "storm"),
}


def get_current_weather(latitude: float, longitude: float, *, timeout: float = 10.0) -> CurrentWeather:
    weather_url = (
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}&"
        "current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        "weather_code,pressure_msl,wind_speed_10m&"
        "timezone=auto"
    )

    response = requests.get(weather_url, timeout=timeout)
    response.raise_for_status()

    data = response.json()
    current = data["current"]
    weather_code = int(current["weather_code"])
    description, icon = WEATHER_CODES.get(weather_code, ("Unknown", "cloudy"))

    return {
        "temperature": round(current["temperature_2m"]),
        "feels_like": round(current["apparent_temperature"]),
        "humidity": round(current["relative_humidity_2m"]),
        "description": description,
        "icon": icon,
        "wind_speed": round(current["wind_speed_10m"]),
        "pressure": round(current["pressure_msl"]),
        "weather_code": weather_code,
    }
