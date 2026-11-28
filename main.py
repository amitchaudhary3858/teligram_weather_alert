import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime

import requests
from dotenv import load_dotenv

from rain_detector import detect_alerts
from telegram_bot import send_telegram_message

# Fixed location: Lassi Hut, Electronic City Phase 1, Bengaluru
LATITUDE = 12.8535452
LONGITUDE = 77.6641856
TIMEZONE = "Asia/Kolkata"

STATE_FILE = Path("state.json")
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

load_dotenv()


def load_state():
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print("Could not read state.json; starting with fresh state.")
        return {}


def save_state(state):
    STATE_FILE.write_text(
        json.dumps(state, indent=2), encoding="utf-8"
    )


def fetch_weather():
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "timezone": TIMEZONE,
        "forecast_days": 2,
        "current": "precipitation,rain,showers,weather_code",
        "minutely_15": "precipitation,rain,showers,weather_code",
        "hourly": "precipitation,precipitation_probability,weather_code",
    }
    response = requests.get(WEATHER_URL, params=params, timeout=25)
    response.raise_for_status()
    return response.json()


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        raise RuntimeError(
            "Add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in GitHub Secrets."
        )

    weather = fetch_weather()
    state = load_state()
    alerts, state = detect_alerts(weather, state, TIMEZONE)

    # Send messages first. If Telegram fails, the workflow fails and state
    # is not committed, allowing the next run to retry the alert.
    for message in alerts:
        send_telegram_message(token, chat_id, message)

    save_state(state)
    now = datetime.now(ZoneInfo(TIMEZONE))
    print(f"Weather check completed: {now:%Y-%m-%d %H:%M:%S %Z}")
    print(f"Alerts sent: {len(alerts)}")


if __name__ == "__main__":
    main()
