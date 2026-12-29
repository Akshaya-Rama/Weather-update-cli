# Real-Time Weather CLI

A lightweight, zero-dependency Python terminal application that fetches and displays live weather conditions for any city using the public [Open-Meteo API](https://open-meteo.com/) (no API key required).

## Features

- Connects to public REST API endpoints without authentication or API keys
- Resolves any city name to geographic coordinates via the Open-Meteo Geocoding API
- Fetches and parses real-time JSON weather data (condition, temperature, feels-like temperature, humidity, wind speed, and surface pressure)
- Supports both interactive terminal mode and single-command CLI lookups
- Built exclusively with Python's standard library (`urllib` and `json`)

## API Endpoints Used

- **Geocoding API:** `https://geocoding-api.open-meteo.com/v1/search`
- **Current Weather API:** `https://api.open-meteo.com/v1/forecast`

## Prerequisites

- Python 3.8 or higher
- An active internet connection

No third-party packages are required.

## Usage

### 1. Clone the repository

```bash
git clone [https://github.com/<your-username>/realtime-weather-cli.git](https://github.com/Akshaya-Rama/Weather-update-cli.git)
cd realtime-weather-cli
```

### 2. Run in interactive mode

```bash
python3 weather_cli.py
```

### 3. Run with a city argument

```bash
python3 weather_cli.py Bengaluru
```

### Example Output

```text
Fetching live weather for 'Bengaluru'...

================================================
  REAL-TIME WEATHER: Bengaluru, Karnataka, India
================================================
  Condition   : Partly cloudy
  Temperature : 26.8 °C
  Feels Like  : 27.4 °C
  Humidity    : 54 %
  Wind Speed  : 10.2 km/h
  Pressure    : 1014.1 hPa
  Coordinates : 12.9719, 77.5937
  Updated At  : 2026-12-29T10:15 IST
================================================
```

## Project Structure

```text
realtime-weather-cli/
├── weather_cli.py     # Main terminal application
├── README.md          # Project documentation
├── requirements.txt   # Dependency notes (standard library only)
├── .gitignore         # Git ignore rules for Python and IDEs
└── LICENSE            # MIT License
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
