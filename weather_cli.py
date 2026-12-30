#!/usr/bin/env python3
"""
Real-Time Weather CLI — API Key Integration (Bonus Task)

Connects to the OpenWeatherMap Current Weather API using an API key
loaded securely from a local `.env` file (never hardcoded or printed).

Endpoint used:
  - OpenWeatherMap Current Weather API:
    https://api.openweathermap.org/data/2.5/weather

Usage:
  python weather_cli.py              # Interactive mode
  python weather_cli.py Mangaluru    # Direct single-city lookup
"""

from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

API_URL = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT = 10  # seconds
ENV_VAR_NAME = "OPENWEATHER_API_KEY"


def load_env_file() -> None:
    """Load environment variables from a local .env file."""
    env_path = Path(__file__).resolve().parent / ".env"
    if load_dotenv is not None:
        load_dotenv(dotenv_path=env_path)
        return

    # Standard-library fallback if python-dotenv is not installed
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_api_key() -> str:
    """Retrieve the API key from the environment without exposing it."""
    load_env_file()
    api_key = os.getenv(ENV_VAR_NAME, "").strip()
    if not api_key or api_key == "your_openweathermap_api_key_here":
        raise ValueError(
            f"Missing {ENV_VAR_NAME}. Copy '.env.example' to '.env' and "
            "add your OpenWeatherMap API key."
        )
    return api_key


def sanitize_error(message: str, api_key: str) -> str:
    """Ensure the API key can never appear in any terminal error output."""
    if api_key:
        return message.replace(api_key, "[REDACTED]")
    return message


def fetch_weather(city: str, api_key: str) -> dict:
    """Fetch live weather JSON from OpenWeatherMap for the given city."""
    params = urllib.parse.urlencode(
        {
            "q": city,
            "appid": api_key,
            "units": "metric",
        }
    )
    url = f"{API_URL}?{params}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "RealTimeWeatherCLI-Bonus/1.0"},
    )

    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as response:
            raw_data = response.read().decode("utf-8")
            return json.loads(raw_data)
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise RuntimeError(
                "Authentication failed (HTTP 401). Check your API key in .env "
                "(new OpenWeatherMap keys can take 10–30 minutes to activate)."
            ) from None
        if exc.code == 404:
            raise ValueError(
                f"City '{city}' not found. Please check the spelling."
            ) from None
        safe_reason = sanitize_error(str(exc.reason), api_key)
        raise RuntimeError(f"API returned HTTP {exc.code}: {safe_reason}") from None
    except urllib.error.URLError as exc:
        safe_reason = sanitize_error(str(exc.reason), api_key)
        raise RuntimeError(f"Network error: {safe_reason}") from None
    except json.JSONDecodeError:
        raise RuntimeError("Failed to decode JSON response from API.") from None


def format_local_time(unix_ts: int, tz_offset_seconds: int) -> str:
    """Convert a UTC timestamp and timezone offset into a readable local time."""
    tz = timezone(timedelta(seconds=tz_offset_seconds))
    dt = datetime.fromtimestamp(unix_ts, tz=tz)
    return dt.strftime("%Y-%m-%d %H:%M UTC%z")


def display_weather(data: dict) -> None:
    """Format and print the fetched weather JSON in the terminal."""
    city = data.get("name", "Unknown")
    country = data.get("sys", {}).get("country", "")
    location = f"{city}, {country}" if country else city

    weather_list = data.get("weather") or [{}]
    description = weather_list[0].get("description", "N/A").capitalize()

    main = data.get("main", {})
    wind = data.get("wind", {})
    coord = data.get("coord", {})

    temp = main.get("temp", "N/A")
    feels_like = main.get("feels_like", "N/A")
    humidity = main.get("humidity", "N/A")
    pressure = main.get("pressure", "N/A")
    wind_ms = wind.get("speed")
    wind_kmh = f"{wind_ms * 3.6:.1f} km/h" if isinstance(wind_ms, (int, float)) else "N/A"
    visibility_m = data.get("visibility")
    visibility_km = (
        f"{visibility_m / 1000:.1f} km"
        if isinstance(visibility_m, (int, float))
        else "N/A"
    )

    timestamp = data.get("dt")
    tz_offset = data.get("timezone", 0)
    updated_at = (
        format_local_time(timestamp, tz_offset)
        if isinstance(timestamp, int)
        else "N/A"
    )

    line = "=" * 52
    print(f"\n{line}")
    print(f"  REAL-TIME WEATHER: {location}")
    print(line)
    print("  Auth Status : API key loaded securely from .env")
    print(f"  Condition   : {description}")
    print(f"  Temperature : {temp} °C")
    print(f"  Feels Like  : {feels_like} °C")
    print(f"  Humidity    : {humidity} %")
    print(f"  Wind Speed  : {wind_kmh}")
    print(f"  Pressure    : {pressure} hPa")
    print(f"  Visibility  : {visibility_km}")
    if "lat" in coord and "lon" in coord:
        print(f"  Coordinates : {coord['lat']:.4f}, {coord['lon']:.4f}")
    print(f"  Updated At  : {updated_at}")
    print(f"{line}\n")


def lookup_city(city: str, api_key: str) -> bool:
    """Fetch and display weather for a city. Returns True on success."""
    try:
        print(f"Fetching live weather for '{city}'...")
        data = fetch_weather(city, api_key)
        display_weather(data)
        return True
    except (ValueError, RuntimeError) as err:
        print(f"Error: {err}\n", file=sys.stderr)
        return False


def main() -> None:
    try:
        api_key = get_api_key()
    except ValueError as err:
        print(f"Configuration Error: {err}", file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) > 1:
        city = " ".join(sys.argv[1:]).strip()
        success = lookup_city(city, api_key)
        sys.exit(0 if success else 1)

    print("Real-Time Weather Terminal App (OpenWeatherMap API)")
    print("API key loaded securely from .env (hidden).")
    print("Type a city name to check live weather, or 'q' to quit.\n")

    while True:
        try:
            city = input("Enter city name: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break

        if not city:
            continue
        if city.lower() in {"q", "quit", "exit"}:
            print("Goodbye!")
            break

        lookup_city(city, api_key)


if __name__ == "__main__":
    main()
