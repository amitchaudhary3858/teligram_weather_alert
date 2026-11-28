from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


RAIN_CODES = {
    51, 53, 55, 56, 57,  # drizzle / freezing drizzle
    61, 63, 65, 66, 67,  # rain / freezing rain
    80, 81, 82,          # rain showers
}


def _parse_time(value, timezone):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=ZoneInfo(timezone))
    return parsed


def _value(values, index, default=0.0):
    try:
        value = values[index]
        return float(value) if value is not None else default
    except (IndexError, TypeError, ValueError):
        return default


def _is_rain_code(code):
    return int(code) in RAIN_CODES


def _currently_raining(weather):
    current = weather.get("current", {})
    precipitation = float(current.get("precipitation") or 0)
    code = int(current.get("weather_code") or 0)
    return precipitation >= 0.1 or _is_rain_code(code)


def _forecast_intervals(weather, timezone):
    block = weather.get("minutely_15") or {}
    times = block.get("time", [])
    precipitation = block.get("precipitation", [])
    rain = block.get("rain", [])
    showers = block.get("showers", [])
    codes = block.get("weather_code", [])

    intervals = []
    for i, time_value in enumerate(times):
        # Open-Meteo's precipitation is the total; rain/showers are components.
        amount = _value(precipitation, i)
        if amount == 0:
            amount = _value(rain, i) + _value(showers, i)
        code = int(_value(codes, i))
        wet = amount >= 0.1 or _is_rain_code(code)
        intervals.append((_parse_time(time_value, timezone), amount, wet))

    # Fallback for responses without minutely_15 data.
    if not intervals:
        hourly = weather.get("hourly", {})
        for i, time_value in enumerate(hourly.get("time", [])):
            amount = _value(hourly.get("precipitation", []), i)
            probability = _value(
                hourly.get("precipitation_probability", []), i
            )
            code = int(_value(hourly.get("weather_code", []), i))
            wet = amount >= 0.1 or (
                probability >= 60 and _is_rain_code(code)
            )
            intervals.append((_parse_time(time_value, timezone), amount, wet))

    return intervals


def detect_alerts(weather, state, timezone):
    alerts = []
    now = datetime.now(ZoneInfo(timezone))
    intervals = _forecast_intervals(weather, timezone)

    # Alert for rain forecast to begin within the next 45 minutes.
    upcoming = [
        item for item in intervals
        if item[2]
        and timedelta(minutes=-1) <= item[0] - now <= timedelta(minutes=45)
    ]
    if upcoming:
        start_time, _, _ = upcoming[0]
        event_key = start_time.strftime("%Y-%m-%d-%H-%M")
        if state.get("upcoming_alert_key") != event_key:
            minutes = max(0, round((start_time - now).total_seconds() / 60))
            alerts.append(
                "🌧️ RAIN ALERT — Lassi Hut, Electronic City Phase 1\n"
                f"Rain is forecast to start in approximately {minutes} minutes "
                f"(around {start_time:%I:%M %p} IST)."
            )
            state["upcoming_alert_key"] = event_key

    # Heavy rain threshold: at least 2.5 mm in a 15-minute forecast interval.
    heavy = [
        item for item in intervals
        if item[2]
        and item[1] >= 2.5
        and timedelta(minutes=-1) <= item[0] - now <= timedelta(hours=2)
    ]
    if heavy:
        start_time, amount, _ = heavy[0]
        event_key = start_time.strftime("%Y-%m-%d-%H-%M")
        if state.get("heavy_alert_key") != event_key:
            alerts.append(
                "⛈️ HEAVY RAIN WARNING — Lassi Hut, Electronic City Phase 1\n"
                f"Heavy rain is forecast around {start_time:%I:%M %p} IST "
                f"({amount:.1f} mm in a 15-minute interval)."
            )
            state["heavy_alert_key"] = event_key

    # Notify only after rain was actually detected and two checks are dry.
    if _currently_raining(weather):
        state["rain_observed"] = True
        state["dry_checks"] = 0
    elif state.get("rain_observed"):
        state["dry_checks"] = int(state.get("dry_checks", 0)) + 1
        if state["dry_checks"] >= 2:
            alerts.append(
                "☀️ RAIN STOPPED — Lassi Hut, Electronic City Phase 1\n"
                "The latest checks indicate that rain has stopped."
            )
            state["rain_observed"] = False
            state["dry_checks"] = 0
            state["upcoming_alert_key"] = None
            state["heavy_alert_key"] = None

    return alerts, state



