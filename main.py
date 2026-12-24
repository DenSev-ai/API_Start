"""CLI-меню ДЗ VPd01 «Что такое API и как с ним работать».

Пункты меню: 1 — GET по URL, 2 — Страна, 3 — Случайная собака, 0 — Выход.
Дополнительный вызов python main.py --weather <город> печатает три ключевых
поля погодного JSON.
"""
import json
import sys

import requests
from colorama import Fore

import console
import country_info
import http_client
import weather_info

console.setup()

DOG_URL = "https://dog.ceo/api/breeds/image/random"

MENU = """
Меню:
  1 — GET-запрос по URL
  2 — Страна
  3 — Случайная собака
  0 — Выход
"""


def print_json(response: requests.Response) -> None:
    """Напечатать тело ответа: JSON с отступами, остальное как есть."""
    try:
        data = response.json()
    except ValueError:
        print(response.text.strip() or "Тело ответа пустое")
        return
    print(json.dumps(data, ensure_ascii=False, indent=2))


def menu_get_url() -> None:
    """Пункт 1: GET-запрос по адресу, который вводит пользователь."""
    url = input("URL запроса: ").strip()
    if not url:
        print(Fore.RED + "Причина: URL не введён")
        return
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        response = http_client.get(url)
    except requests.RequestException as exc:
        print(Fore.RED + f"Сеть недоступна. Причина: {exc}")
        return
    print(Fore.YELLOW + http_client.status_line(response))
    print(Fore.YELLOW + f"Тип данных: {response.headers.get('content-type', 'не указан')}")
    print(Fore.CYAN + "Тело ответа:")
    print_json(response)


def menu_country() -> None:
    """Пункт 2: сведения о стране через country_info."""
    name = input("Введите страну латиницей, например Italy: ").strip()
    if not name:
        print(Fore.RED + "Причина: название страны не введено")
        return
    try:
        country_info.show_country(name)
    except requests.RequestException as exc:
        print(Fore.RED + f"Сеть недоступна. Причина: {exc}")


def menu_dog() -> None:
    """Пункт 3: ссылка на случайное изображение собаки."""
    try:
        response = http_client.get(DOG_URL)
    except requests.RequestException as exc:
        print(Fore.RED + f"Сеть недоступна. Причина: {exc}")
        return
    if not http_client.status_ok(response):
        print(Fore.RED + http_client.status_line(response))
        return
    payload = response.json()
    print(Fore.YELLOW + http_client.status_line(response))
    print(Fore.CYAN + f"Статус API: {payload.get('status', 'нет данных')}")
    print(Fore.GREEN + f"Ссылка на изображение: {payload.get('message', 'нет данных')}")


def run_weather(city: str) -> int:
    """Печать трёх ключевых полей погоды для города из аргумента."""
    try:
        ok = weather_info.show_weather(city)
    except requests.RequestException as exc:
        print(Fore.RED + f"Сеть недоступна. Причина: {exc}")
        return 1
    return 0 if ok else 1


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "--weather":
        if len(sys.argv) < 3:
            print("Причина: после --weather не указан город")
            return 1
        return run_weather(sys.argv[2])
    actions = {"1": menu_get_url, "2": menu_country, "3": menu_dog}
    while True:
        print(Fore.CYAN + MENU)
        try:
            choice = input("Выберите пункт: ").strip()
        except EOFError:
            print()
            return 0
        if choice == "0":
            print(Fore.YELLOW + "Выход из программы")
            return 0
        action = actions.get(choice)
        if action is None:
            print(Fore.RED + f"Неизвестный пункт меню: «{choice}»")
            continue
        action()


if __name__ == "__main__":
    sys.exit(main())
