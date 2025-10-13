from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from mcp.server.fastmcp import FastMCP

from my_mcp.db.session import SessionLocal
from my_mcp.db.models import WeatherReading, Location

mcp = FastMCP(name="DataTools", host="0.0.0.0", port=8080)

# ---------- TOOLS ----------

@mcp.tool()
def readings_for_city(city: str, hours: int = 6) -> List[Dict[str, Any]]:
    """Return recent weather readings for `city` over the past `hours` hours."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    with SessionLocal() as s:
        loc = s.query(Location).filter_by(name=city).one_or_none()
        if not loc:
            return []
        q = (s.query(WeatherReading)
               .filter(WeatherReading.location_id == loc.id,
                       WeatherReading.observed_at >= cutoff)
               .order_by(WeatherReading.observed_at.desc()))
        rows = q.all()
        return [
            {
                "observed_at": r.observed_at.isoformat(),
                "temperature_c": r.temperature_c,
                "humidity_pct": r.humidity_pct,
                "condition": r.condition,
            } for r in rows
        ]

@mcp.tool()
def average_temp(city: str, hours: int = 6) -> Optional[float]:
    """Average temperature (°C) for `city` for the past `hours` hours."""
    data = readings_for_city(city=city, hours=hours)
    temps = [d["temperature_c"] for d in data if d["temperature_c"] is not None]
    if not temps:
        return None
    return sum(temps) / len(temps)

# ---------- RESOURCES ----------

@mcp.resource("weather://latest")
def latest_weather():
    """Dynamic resource: latest weather reading across all locations."""
    with SessionLocal() as s:
        r = (s.query(WeatherReading)
               .order_by(WeatherReading.observed_at.desc())
               .first())
        if not r:
            return "No readings yet"
        return (
            f"Latest reading: {r.observed_at.isoformat()} "
            f"temp={r.temperature_c}°C humidity={r.humidity_pct}% "
            f"loc_id={r.location_id}"
        )

# ---------- PROMPTS ----------

@mcp.prompt("weather_summary")
def weather_summary(city: str, hours: int = 6):
    """
    Summarize weather for the past N hours.
    Variables:
      - city: City name found in DB (e.g., 'Kraków')
      - hours: Lookback window
    """
    # Prompt messages shown to the client/LLM
    return f"Provide a concise summary of the last {hours} hours of weather in {city}. If no readings, say so."

def main():
    mcp.run("sse")

if __name__ == "__main__":
    main()
