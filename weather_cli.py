#!/usr/bin/env python3
"""
Real-Time Weather CLI (Terminal Application)

Connects to the Open-Meteo Public API (no API key required) to fetch,
parse, and display live weather conditions for any city in the terminal.

Endpoints used:
  - Geocoding API: https://geocoding-api.open-meteo.com/v1/search
  - Weather API:   https://api.open-meteo.com/v1/forecast

Usage:
  python3 weather_cli.py              # Interactive mode
  python3 weather_cli.py Bengaluru    # Direct single-city lookup
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 10  # seconds

# WMO Weather interpretation codes (WW) returned by Open-Meteo
WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def fetch_json(base_url: str, params: dict) -> dict:
    """Send an HTTP GET request and parse the JSON response."""
    query_string = urllib.parse.urlencode(params)
    url = f"{base_url}?{query_string}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "RealTimeWeatherCLI/1.0"},
    )

    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as response:
            if response.status != 200:
                raise RuntimeError(f"HTTP error {response.status}")
            raw_data = response.read().decode("utf-8")
            return json.loads(raw_data)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"API returned HTTP {exc.code}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("Failed to decode JSON response from API.") from exc


def get_coordinates(city: str) -> dict:
    """Resolve a city name to latitude, longitude, and location metadata."""
    data = fetch_json(
        GEOCODING_URL,
        {"name": city, "count": 1, "language": "en", "format": "json"},
    )
    results = data.get("results")
    if not results:
        raise ValueError(f"City '{city}' not found. Please check the spelling.")

    place = results[0]
    return {
        "name": place.get("name", city),
        "region": place.get("admin1", ""),
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def get_current_weather(latitude: float, longitude: float) -> dict:
    """Fetch real-time current weather data for the given coordinates."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ",".join(
            [
                "temperature_2m",
                "relative_humidity_2m",
                "apparent_temperature",
                "weather_code",
                "wind_speed_10m",
                "surface_pressure",
            ]
        ),
        "timezone": "auto",
    }
    data = fetch_json(WEATHER_URL, params)
    if "current" not in data:
        raise RuntimeError("Unexpected API response: missing 'current' weather data.")
    return data


def display_weather(location: dict, weather_data: dict) -> None:
    """Format and print the parsed weather data in the terminal."""
    current = weather_data["current"]
    units = weather_data.get("current_units", {})

    place_parts = [location["name"], location["region"], location["country"]]
    full_location = ", ".join(part for part in place_parts if part)

    code = current.get("weather_code")
    condition = WMO_CODES.get(code, f"Unknown (code {code})")

    temp = current.get("temperature_2m")
    feels_like = current.get("apparent_temperature")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    pressure = current.get("surface_pressure")
    timestamp = current.get("time", "N/A")
    timezone = weather_data.get("timezone_abbreviation", "")

    line = "=" * 48
    print(f"\n{line}")
    print(f"  REAL-TIME WEATHER: {full_location}")
    print(line)
    print(f"  Condition   : {condition}")
    print(f"  Temperature : {temp} {units.get('temperature_2m', '°C')}")
    print(f"  Feels Like  : {feels_like} {units.get('apparent_temperature', '°C')}")
    print(f"  Humidity    : {humidity} {units.get('relative_humidity_2m', '%')}")
    print(f"  Wind Speed  : {wind} {units.get('wind_speed_10m', 'km/h')}")
    print(f"  Pressure    : {pressure} {units.get('surface_pressure', 'hPa')}")
    print(f"  Coordinates : {location['latitude']:.4f}, {location['longitude']:.4f}")
    print(f"  Updated At  : {timestamp} {timezone}".rstrip())
    print(f"{line}\n")


def lookup_city(city: str) -> bool:
    """Fetch and display weather for a city. Returns True on success."""
    try:
        print(f"Fetching live weather for '{city}'...")
        location = get_coordinates(city)
        weather_data = get_current_weather(location["latitude"], location["longitude"])
        display_weather(location, weather_data)
        return True
    except (ValueError, RuntimeError) as err:
        print(f"Error: {err}\n", file=sys.stderr)
        return False


def main() -> None:
    # Support direct CLI invocation: python3 weather_cli.py <city name>
    if len(sys.argv) > 1:
        city = " ".join(sys.argv[1:]).strip()
        success = lookup_city(city)
        sys.exit(0 if success else 1)

    # Interactive terminal loop
    print("Real-Time Weather Terminal App (Powered by Open-Meteo Public API)")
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

        lookup_city(city)


if __name__ == "__main__":
    main()
