# Real-Time Weather CLI

## Project Description

**Real-Time Weather CLI** is a lightweight Python terminal application that connects to live weather REST APIs, fetches and parses real-time JSON responses, and displays formatted current weather conditions directly in the command line—without any graphical user interface or web page.

The repository includes two branches:
- **`main` (Core Task):** Integrates the keyless public **Open-Meteo API** using only Python's standard library.
- **`bonus-api-key` (Bonus Track):** Integrates the authenticated **OpenWeatherMap Current Weather API** with secure `.env`-based API key management.

## API Name and Endpoints Used

| Branch | API Name | Authentication | Endpoint(s) Used |
| :--- | :--- | :--- | :--- |
| `main` | Open-Meteo Public API | None (No API key required) | `https://geocoding-api.open-meteo.com/v1/search` and `https://api.open-meteo.com/v1/forecast` |
| `bonus-api-key` | OpenWeatherMap Current Weather API | API Key (`appid` query parameter) | `https://api.openweathermap.org/data/2.5/weather` |

## Key Project Files

- **File containing the API integration code:** `weather_cli.py`
- **File used to store the API key (Bonus Track):** `.env` *(excluded from Git via `.gitignore`; use `.env.example` as the template)*
- **Dependencies file:** `requirements.txt`

## Prerequisites

- Python 3.8 or higher
- An active internet connection

## Instructions to Run the Application

### 1. Clone the Repository

```bash
git clone https://github.com/Akshaya-Rama/Weather-update-cli.git
cd Weather-update-cli
```

### 2. Run the Core Version (`main` branch — No API Key Required)

```bash
git checkout main
python weather_cli.py
```

Or pass a city name directly as a command-line argument:

```bash
python weather_cli.py Mangaluru
```

### 3. Run the Bonus Track (`bonus-api-key` branch — API Key via `.env`)

1. Switch to the bonus branch:
   ```bash
   git checkout bonus-api-key
   ```
2. Install the dependency (`python-dotenv`):
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Obtain a free API key from [OpenWeatherMap](https://www.google.com/search?q=https%3A%2F%2Fhome.openweathermap.org%2Fusers%2Fsign_up) (under **My API Keys**).
4. Create a local `.env` file from `.env.example`:
   ```bash
   copy .env.example .env
   ```
   *(On Linux/macOS, use `cp .env.example .env`.)*
5. Open `.env` and add your API key:
   ```env
   OPENWEATHER_API_KEY=your_actual_api_key
   ```
6. Run the application:
   ```bash
   python weather_cli.py Mangaluru
   ```
   Or run `python weather_cli.py` for interactive mode.

## Security Practices (Bonus Track)

- The API key is stored locally in `.env` and loaded at runtime using `python-dotenv` / `os.getenv("OPENWEATHER_API_KEY")`—never hardcoded in `weather_cli.py`.
- `.env` is listed in `.gitignore` so secrets are never pushed to GitHub. You can verify this with:
  ```bash
  git check-ignore -v .env
  ```
- Only `.env.example` (with a placeholder value) is committed to the repository.
- Error messages redact the API key before printing to the terminal.

## Example Terminal Output

```text
Fetching live weather for 'Mangaluru'...

====================================================
  REAL-TIME WEATHER: Mangaluru, IN
====================================================
  Auth Status : API key loaded securely from .env
  Condition   : Scattered clouds
  Temperature : 29.8 °C
  Feels Like  : 33.4 °C
  Humidity    : 68 %
  Wind Speed  : 12.6 km/h
  Pressure    : 1012 hPa
  Visibility  : 8.0 km
  Coordinates : 12.9141, 74.8560
  Updated At  : 2026-12-29 23:15 UTC+0530
====================================================
```

## License

This project is licensed under the MIT License. See `LICENSE` for details.
