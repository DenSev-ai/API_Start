"""Самопроверка проекта по критериям ДЗ VPd01, запуск: python checks.py.

Проверки неинтерактивные: сетевые запросы выполняются напрямую через
http_client, пункты меню проверяются по исходному тексту main.py.
"""
import inspect
import sys

import requests

import console
import country_info
import http_client
import main as app
import weather_info

console.setup()


def check_signature():
    params = inspect.signature(http_client.get).parameters
    names = list(params)
    ok = (names[:3] == ["url", "params", "timeout"]
          and params["params"].default is None
          and params["timeout"].default == 10)
    return ok, f"параметры функции: {names}"


def check_dog():
    response = http_client.get("https://dog.ceo/api/breeds/image/random")
    payload = response.json()
    link = payload.get("message", "")
    ok = (http_client.status_ok(response) and payload.get("status") == "success"
          and link.startswith("https://images.dog.ceo/"))
    return ok, f"статус {response.status_code}, поле status={payload.get('status')}, ссылка {link}"


def check_country():
    country = country_info.fetch_country("Italy")
    if country is None:
        return False, "ответ по стране не получен"
    fields = country_info.pick_fields(country)
    ok = (fields["common"] == "Italy" and fields["capital"] == "Rome"
          and isinstance(fields["population"], int) and fields["population"] > 0)
    return ok, (f"common={fields['common']}, capital={fields['capital']}, "
                f"population={fields['population']}, валюта={fields['currencies']}")


def check_country_404():
    country = country_info.fetch_country("Zzzzzland")
    response = http_client.get(country_info.COUNTRIES_URL.format(name="zzzzzland"), timeout=20)
    ok = country is None and response.status_code == 404
    return ok, f"код ответа {response.status_code}, fetch_country вернул {country!r}"


def check_weather():
    place = weather_info.find_city("Ufa")
    if place is None:
        return False, "город не найден геокодером"
    payload = weather_info.current_weather(place["latitude"], place["longitude"])
    if payload is None:
        return False, f"прогноз не получен, координаты {place['latitude']}, {place['longitude']}"
    fields = weather_info.pick_fields(payload)
    ok = all(value != "нет данных" for value in fields.values())
    return ok, (f"{place.get('name')}, {place.get('country')}, температура {fields['temperature']}, "
                f"влажность {fields['humidity']}, ветер {fields['wind']}")


def check_post():
    payload = {"city": "Ufa", "lesson": "VPd01"}
    response = http_client.post("https://httpbin.org/post", payload, timeout=20)
    echoed = response.json().get("json") if http_client.status_ok(response) else None
    return echoed == payload, f"статус {response.status_code}, поле json={echoed}"


def check_status_404():
    response = http_client.get("https://httpbin.org/status/404", timeout=20)
    ok = not http_client.status_ok(response) and response.status_code == 404
    return ok, f"status_ok={http_client.status_ok(response)}, строка: {http_client.status_line(response)}"


def check_menu():
    source = inspect.getsource(app)
    required = ["1 — GET-запрос по URL", "2 — Страна", "3 — Случайная собака", "0 — Выход"]
    missing = [item for item in required if item not in source]
    return not missing, f"отсутствуют: {missing}" if missing else "все четыре пункта на месте"


CHECKS = [
    ("1. Сигнатура http_client.get(url, params=None, timeout=10)", check_signature),
    ("2. GET dog.ceo: JSON и ссылка на изображение", check_dog),
    ("3. Страна Italy: три ключевых поля из JSON", check_country),
    ("4. Неизвестная страна: код 404 без трейсбека", check_country_404),
    ("5. Погода: temperature_2m, relative_humidity_2m, wind_speed_10m", check_weather),
    ("6. POST на httpbin.org/post возвращает отправленное тело", check_post),
    ("7. Проверка статуса на httpbin.org/status/404", check_status_404),
    ("8. Меню main.py содержит пункты 1, 2, 3, 0", check_menu),
]


def observation() -> None:
    """Отдельное наблюдение: адрес стран из урока отвечает заглушкой о версии v5."""
    url = "https://restcountries.com/v3.1/name/Italy"
    try:
        response = http_client.get(url, timeout=20)
        data = response.json()
        errors = data.get("errors") or [{}]
        code = errors[0].get("code", "нет кода")
        print(f"\nНаблюдение: {url} -> HTTP {response.status_code}, success={data.get('success')}, "
              f"код ошибки {code}")
    except (requests.RequestException, ValueError) as exc:
        print(f"\nНаблюдение: запрос к {url} не выполнен, причина: {exc}")


def main() -> int:
    print("Самопроверка ДЗ VPd01 «Что такое API и как с ним работать»\n")
    passed = 0
    for title, func in CHECKS:
        try:
            ok, detail = func()
        except Exception as exc:  # проверка не должна ронять весь прогон
            ok, detail = False, f"исключение {type(exc).__name__}: {exc}"
        passed += int(ok)
        print(f"[{'OK  ' if ok else 'FAIL'}] {title}\n       {detail}")
    observation()
    print(f"\nИтог: пройдено {passed} из {len(CHECKS)} проверок")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
