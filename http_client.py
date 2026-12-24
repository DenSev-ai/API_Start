"""HTTP-клиент проекта: GET- и POST-запросы и базовая проверка статуса.

Модуль выделен по требованию среднего уровня ДЗ VPd01. Остальные модули
проекта обращаются к сети только через его функции.
"""
from typing import Any, Optional

import requests

DEFAULT_TIMEOUT = 10


def get(url: str, params: Optional[dict] = None,
        timeout: int = DEFAULT_TIMEOUT) -> requests.Response:
    """Выполнить GET-запрос и вернуть объект ответа requests."""
    return requests.get(url, params=params, timeout=timeout)


def post(url: str, payload: Optional[dict] = None,
         timeout: int = DEFAULT_TIMEOUT) -> requests.Response:
    """Выполнить POST-запрос с JSON-телом и вернуть объект ответа requests."""
    return requests.post(url, json=payload, timeout=timeout)


def status_ok(response: requests.Response) -> bool:
    """Базовая проверка статуса: True для успешных кодов 200-299."""
    return 200 <= response.status_code < 300


def status_line(response: requests.Response) -> str:
    """Короткая строка о результате запроса для консоли."""
    if status_ok(response):
        return f"Статус {response.status_code}. Запрос выполнен"
    reason = response.reason or "описание отсутствует"
    return f"Статус {response.status_code}. Ошибка сервера, причина: {reason}"
