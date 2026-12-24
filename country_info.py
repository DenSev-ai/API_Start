"""Сведения о стране: запрос к API, разбор JSON и цветной вывод в консоль.

Структура ответа совпадает с restcountries v3.1, который разбирается в уроке.
Сам адрес из урока с 2026 года отвечает заглушкой о переходе на версию v5 с
ключом, поэтому проект обращается к зеркалу того же набора данных.
"""
import sys
from typing import Any, Optional

from colorama import Fore

import console
import http_client

console.setup()

COUNTRIES_URL = "https://studies.cs.helsinki.fi/restcountries/api/name/{name}"
REQUEST_TIMEOUT = 20


def fetch_country(name: str) -> Optional[dict]:
    """Вернуть разобранный JSON по названию страны или None при ошибке."""
    url = COUNTRIES_URL.format(name=name.strip().lower())
    response = http_client.get(url, timeout=REQUEST_TIMEOUT)
    if response.status_code == 404:
        print(Fore.RED + f"Страна «{name}» не найдена в справочнике")
        return None
    if not http_client.status_ok(response):
        print(Fore.RED + http_client.status_line(response))
        return None
    return response.json()


def pick_fields(country: dict) -> dict:
    """Выделить из ответа ключевые поля страны."""
    name = country.get("name") or {}
    languages = ", ".join((country.get("languages") or {}).values())
    currencies = []
    for code, info in (country.get("currencies") or {}).items():
        title = f"{info.get('name', code)}, {code}"
        symbol = info.get("symbol")
        if symbol:
            title += f", {symbol}"
        currencies.append(title)
    flags = country.get("flags") or {}
    return {
        "common": name.get("common", "нет данных"),
        "official": name.get("official", "нет данных"),
        "capital": ", ".join(country.get("capital") or []),
        "region": country.get("region", "нет данных"),
        "subregion": country.get("subregion", "нет данных"),
        "languages": languages,
        "currencies": "; ".join(currencies),
        "population": country.get("population"),
        "area": country.get("area"),
        "tld": ", ".join(country.get("tld") or []),
        "cca2": country.get("cca2", "нет данных"),
        "flag": flags.get("png", "нет данных"),
    }


def _number(value: Any, unit: str = "") -> str:
    """Отформатировать число с пробелами между разрядами."""
    if isinstance(value, (int, float)):
        text = f"{value:,.0f}".replace(",", " ") if unit == "км²" else f"{value:,}".replace(",", " ")
        return f"{text} {unit}".strip()
    return "нет данных"


def print_country(fields: dict) -> None:
    """Напечатать сведения о стране в цвете."""
    print()
    print(Fore.CYAN + f"Страна: {fields['common']}")
    print(Fore.CYAN + f"Официальное название: {fields['official']}")
    print(Fore.YELLOW + f"Столица: {fields['capital'] or 'нет данных'}")
    print(Fore.YELLOW + f"Регион: {fields['region']}, {fields['subregion']}")
    print(Fore.GREEN + f"Языки: {fields['languages'] or 'нет данных'}")
    print(Fore.GREEN + f"Валюта: {fields['currencies'] or 'нет данных'}")
    print(Fore.MAGENTA + f"Население: {_number(fields['population'])}")
    print(Fore.MAGENTA + f"Площадь: {_number(fields['area'], 'км²')}")
    print(Fore.BLUE + f"Домен верхнего уровня: {fields['tld'] or 'нет данных'}")
    print(Fore.BLUE + f"Код страны: {fields['cca2']}")
    print(Fore.BLUE + f"Флаг: {fields['flag']}")


def show_country(name: str) -> bool:
    """Запросить страну, разобрать JSON и вывести ключевые поля."""
    country = fetch_country(name)
    if country is None:
        return False
    print_country(pick_fields(country))
    return True


def main() -> int:
    if len(sys.argv) < 2:
        print("Причина: не передано название страны. Пример вызова: python country_info.py Italy")
        return 1
    return 0 if show_country(sys.argv[1]) else 1


if __name__ == "__main__":
    sys.exit(main())
