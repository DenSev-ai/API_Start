"""Текущая погода по городу: три ключевых поля из JSON-ответа.

Геокодинг и прогноз отдаёт open-meteo.com, ключ не нужен. Поле с температурой
называется temperature_2m, влажность relative_humidity_2m, ветер wind_speed_10m.
"""
import sys
import time as timer
from typing import Any, Optional

import requests
from colorama import Fore

import console
import http_client

console.setup()

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
CURRENT_FIELDS = "temperature_2m,relative_humidity_2m,wind_speed_10m"
REQUEST_TIMEOUT = 15
ATTEMPTS = 3


def _request(url: str, params: dict, attempts: int = ATTEMPTS) -> requests.Response:
    """Повторить GET-запрос при обрыве соединения."""
    last_error = None
    for attempt in range(attempts):
        try:
            return http_client.get(url, params=params, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            last_error = exc
            if attempt + 1 < attempts:
                timer.sleep(2)
    raise last_error


def find_city(city: str) -> Optional[dict]:
    """Найти город и вернуть его координаты."""
    response = _request(GEO_URL, {"name": city, "count": 1, "language": "ru", "format": "json"})
    if not http_client.status_ok(response):
        print(Fore.RED + http_client.status_line(response))
        return None
    results = response.json().get("results") or []
    if not results:
        print(Fore.RED + f"Город «{city}» не найден в справочнике геокодера")
        return None
    return results[0]


def current_weather(latitude: float, longitude: float) -> Optional[dict]:
    """Запросить текущую погоду по координатам."""
    response = _request(FORECAST_URL, {"latitude": latitude, "longitude": longitude,
                                       "current": CURRENT_FIELDS, "timezone": "auto"})
    if not http_client.status_ok(response):
        print(Fore.RED + http_client.status_line(response))
        return None
    payload = response.json()
    return {"current": payload.get("current") or {},
            "units": payload.get("current_units") or {}}


def pick_fields(payload: dict) -> dict:
    """Выделить три ключевых поля ответа: температуру, влажность, ветер."""
    current = payload["current"]
    units = payload["units"]

    def value(key: str) -> str:
        raw = current.get(key)
        unit = units.get(key, "")
        if raw is None:
            return "нет данных"
        return f"{raw} {unit}".strip()

    return {
        "time": str(current.get("time", "нет данных")),
        "temperature": value("temperature_2m"),
        "humidity": value("relative_humidity_2m"),
        "wind": value("wind_speed_10m"),
    }


def show_weather(city: str) -> bool:
    """Найти город, запросить погоду и напечатать ключевые поля."""
    place = find_city(city)
    if place is None:
        return False
    payload = current_weather(place["latitude"], place["longitude"])
    if payload is None:
        return False
    fields = pick_fields(payload)
    country = place.get("country", "")
    title = place.get("name", city)
    print()
    print(Fore.CYAN + f"Погода: {title}" + (f", {country}" if country else ""))
    print(Fore.YELLOW + f"Время наблюдения: {fields['time']}")
    print(Fore.RED + f"Температура: {fields['temperature']}")
    print(Fore.BLUE + f"Влажность: {fields['humidity']}")
    print(Fore.GREEN + f"Ветер: {fields['wind']}")
    return True


def main() -> int:
    if len(sys.argv) < 2:
        print("Причина: не передан город. Пример вызова: python weather_info.py Ufa")
        return 1
    try:
        ok = show_weather(sys.argv[1])
    except requests.RequestException as exc:
        print(Fore.RED + f"Сеть недоступна. Причина: {exc}")
        return 1
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
