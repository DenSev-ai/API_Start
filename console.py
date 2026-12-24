"""Общая настройка консоли проекта: UTF-8 при перенаправлении вывода и цвета.

Модули вызывают setup() при импорте. Повторный вызов ничего не меняет.
"""
import sys

from colorama import init

_configured = False


def setup() -> None:
    """Включить UTF-8 для перенаправленного вывода и инициализировать colorama."""
    global _configured
    if _configured:
        return
    if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    init(autoreset=True, strip=not sys.stdout.isatty())
    _configured = True
