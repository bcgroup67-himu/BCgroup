
import time
import httpx
from fastapi import HTTPException

URL = "https://api.open-meteo.com/v1/forecast"
CACHE_SECONDS = 600
_cache = {}


async def fetch_forecast(lat: float, lon: float) -> dict:
    key = (round(lat, 2), round(lon, 2))

    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": (
            "temperature_2m,relative_humidity_2m,"
            "precipitation,wind_speed_10m,weather_code"
        ),
        "daily": (
            "temperature_2m_max,temperature_2m_min,"
            "precipitation_sum,precipitation_probability_max,"
            "wind_speed_10m_max,weather_code"
        ),
        "timezone": "auto",
        "forecast_days": 7
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(URL, params=params)
            response.raise_for_status()

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Weather service unavailable. Check your internet connection."
        )

    raw = response.json()
    current = raw["current"]
    daily = raw["daily"]

    result = {
        "current": {
            "temp": current.get("temperature_2m"),
            "humidity": current.get("relative_humidity_2m"),
            "rain": current.get("precipitation"),
            "wind": current.get("wind_speed_10m"),
            "code": current.get("weather_code")
        },
        "daily": [
            {
                "date": daily["time"][i],
                "tmax": daily["temperature_2m_max"][i],
                "tmin": daily["temperature_2m_min"][i],
                "rain": daily["precipitation_sum"][i],
                "rain_prob": daily["precipitation_probability_max"][i],
                "wind_max": daily["wind_speed_10m_max"][i],
                "code": daily["weather_code"][i]
            }
            for i in range(len(daily["time"]))
        ]
    }

    _cache[key] = (time.time(), result)
    return result
