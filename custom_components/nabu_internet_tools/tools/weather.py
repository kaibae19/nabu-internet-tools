"""get_weather_forecast — multi-day weather via open-meteo (free, no API key)."""
from __future__ import annotations

from typing import Any

import httpx
import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm

# WMO weather codes → short text (subset; covers the common cases). The full
# list is at https://open-meteo.com/en/docs#weather_variable_documentation
_WMO = {
    0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "freezing fog",
    51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain",
    66: "light freezing rain", 67: "freezing rain",
    71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow grains",
    80: "light showers", 81: "showers", 82: "heavy showers",
    85: "snow showers", 86: "heavy snow showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "severe thunderstorm with hail",
}


async def _geocode(client: httpx.AsyncClient, query: str) -> tuple[float, float, str] | None:
    """Resolve a place name to (lat, lon, display_name). None on miss."""
    r = await client.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": query, "count": 1, "language": "en", "format": "json"},
    )
    r.raise_for_status()
    results = r.json().get("results") or []
    if not results:
        return None
    hit = results[0]
    name = ", ".join(p for p in (hit.get("name"), hit.get("admin1"), hit.get("country")) if p)
    return float(hit["latitude"]), float(hit["longitude"]), name


class WeatherForecastTool(llm.Tool):
    """Multi-day weather forecast for any location."""

    name = "get_weather_forecast"
    description = (
        "Get the weather forecast for a location. Returns daily highs, lows, "
        "conditions, and precipitation for the next 1-7 days. If no location is "
        "given, uses the Home Assistant home zone. Units are Fahrenheit and inches."
    )
    parameters = vol.Schema(
        {
            vol.Optional(
                "location",
                description="Place name like 'Santa Clara, CA' or 'London'. Omit for home.",
            ): str,
            vol.Optional(
                "days",
                description="How many days of forecast (1-7).",
                default=3,
            ): vol.All(vol.Coerce(int), vol.Range(min=1, max=7)),
        }
    )

    async def async_call(
        self,
        hass: HomeAssistant,
        tool_input: llm.ToolInput,
        llm_context: llm.LLMContext,
    ) -> dict[str, Any]:
        args = tool_input.tool_args
        days = int(args.get("days", 3))

        async with httpx.AsyncClient(timeout=10.0) as client:
            location_arg = args.get("location")
            if location_arg:
                geo = await _geocode(client, location_arg)
                if geo is None:
                    return {"error": f"Could not find location '{location_arg}'"}
                lat, lon, place = geo
            else:
                lat = hass.config.latitude
                lon = hass.config.longitude
                place = hass.config.location_name or "Home"

            r = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum",
                    "temperature_unit": "fahrenheit",
                    "precipitation_unit": "inch",
                    "wind_speed_unit": "mph",
                    "timezone": "auto",
                    "forecast_days": days,
                },
            )
            r.raise_for_status()
            data = r.json().get("daily", {})

        dates = data.get("time", [])
        highs = data.get("temperature_2m_max", [])
        lows = data.get("temperature_2m_min", [])
        codes = data.get("weather_code", [])
        precip = data.get("precipitation_sum", [])

        forecast = []
        for i, date in enumerate(dates):
            forecast.append(
                {
                    "date": date,
                    "high_f": round(highs[i]) if i < len(highs) else None,
                    "low_f": round(lows[i]) if i < len(lows) else None,
                    "condition": _WMO.get(codes[i] if i < len(codes) else -1, "unknown"),
                    "precipitation_in": round(precip[i], 2) if i < len(precip) else None,
                }
            )

        return {"location": place, "forecast": forecast}
