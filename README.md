# ДЗ VPd01 «Что такое API и как с ним работать»

Урок: <https://university.zerocoder.ru/pl/teach/control/lesson/view?id=349871443&editMode=0>

Трек: средний уровень плюс обязательный минимум. Живой прогон выполнен 24.12.2026.

## Что сделано

- CLI-меню на русском языке с пунктами `1 — GET-запрос по URL`, `2 — Страна`, `3 — Случайная собака`, `0 — Выход` (`main.py`).
- HTTP-функции вынесены в отдельный модуль `http_client.py` и включают `get(url, params=None, timeout=10)`, `post(url, payload=None, timeout=10)`, `status_ok(response)` и `status_line(response)`.
- Разбор JSON по стране живёт в `country_info.py`, ключевые поля печатаются цветом через `colorama`.
- Погодный сценарий `python main.py --weather Ufa` достаёт из JSON три ключевых поля, среди них температура `temperature_2m` — ближайший аналог поля `main_temp` из текста задания (`weather_info.py`).
- Неинтерактивная самопроверка `checks.py` закрывает восемь критериев задания и печатает итог по каждой проверке.

Стек: Python 3.12.10, requests 2.34.2, colorama 0.4.6. Виртуальное окружение не создавалось, оба пакета стоят в глобальном Python.

## Дерево репозитория

```
main.py                     CLI-меню 1/2/3/0, флаг --weather, печать JSON с отступами
http_client.py              GET и POST, проверка статуса 200-299, строка статуса
country_info.py             запрос страны, pick_fields, цветной вывод через colorama
weather_info.py             геокодинг open-meteo и три ключевых поля погоды
console.py                  UTF-8 при перенаправлении вывода и инициализация colorama
checks.py                   самопроверка по восьми критериям задания
requirements.txt            requests и colorama с зафиксированными версиями
.gitignore                  venv, __pycache__, .env
docs/console_output.txt     сохранённый вывод самопроверки
docs/menu_demo.txt          демонстрационный прогон меню
docs/weather_demo.txt       вывод сценария --weather Ufa
```

## Порядок запуска

```
pip install -r requirements.txt
python main.py
python main.py --weather Ufa
python checks.py
```

Пункты 1 и 2 меню ждут ввода с клавиатуры, пункт 3 и флаг `--weather` работают без ввода. Для пункта 1 подходит любой адрес, например `https://httpbin.org/json`. Пункт 2 принимает название страны латиницей, например `Italy` или `Germany`.

Виртуальное окружение по уроку создаётся командой `python -m venv venv`, папка `venv` внесена в `.gitignore`.

## Чем закрыт каждый пункт задания

| Требование задания | Что сделано | Что получено |
| --- | --- | --- |
| Минимум. Повторить код урока и сделать запросы по странам | `country_info.py` повторяет разбор ответа restcountries из урока, пункт 2 меню вызывает его | Italy и Germany, ключевые поля в консоли |
| Минимум. Получить ответ в формате JSON | `http_client.get` возвращает `requests.Response`, `main.print_json` печатает JSON с отступами | ответ `https://httpbin.org/json` в пункте 1 меню |
| Минимум. Выделить два-три ключевых поля, например `main_temp` | `weather_info.pick_fields` берёт `temperature_2m`, `relative_humidity_2m`, `wind_speed_10m`, `country_info.pick_fields` берёт двенадцать полей страны | −9.4 °C, 71 %, 5.4 km/h по Уфе |
| Средний. Пункт меню «Случайная собака» | пункт 3 обращается к `https://dog.ceo/api/breeds/image/random` и печатает поле `message` | ссылка на изображение собаки |
| Средний. Модуль `http_client.py` с `get(url, params=None, timeout=10)` | модуль содержит `get`, `post`, `status_ok`, `status_line`, проверка 1 читает сигнатуру через `inspect` | `['url', 'params', 'timeout']`, значения по умолчанию `None` и `10` |
| Средний. Меню на русском языке 1/2/3/0 | константа `MENU` в `main.py`, ввод через `input` | проверка 8 находит все четыре пункта |
| Формат сдачи. GitHub-репозиторий | публикация в <https://github.com/DenSev-ai/API_Start> | один коммит в ветке `main` |

## Результаты прогона

Прогон от 24.12.2026, полные тексты лежат в `docs/console_output.txt`, `docs/menu_demo.txt` и `docs/weather_demo.txt`. Самопроверка `python checks.py` вернула код 0 и итог «пройдено 8 из 8 проверок».

```
[OK  ] 1. Сигнатура http_client.get(url, params=None, timeout=10)
       параметры функции: ['url', 'params', 'timeout']
[OK  ] 2. GET dog.ceo: JSON и ссылка на изображение
       статус 200, поле status=success, ссылка https://images.dog.ceo/breeds/elkhound-norwegian/n02091467_3408.jpg
[OK  ] 3. Страна Italy: три ключевых поля из JSON
       common=Italy, capital=Rome, population=59554023, валюта=Euro, EUR, €
[OK  ] 4. Неизвестная страна: код 404 без трейсбека
[OK  ] 5. Погода: temperature_2m, relative_humidity_2m, wind_speed_10m
       Уфа, Россия, температура -9.4 °C, влажность 71 %, ветер 5.4 km/h
[OK  ] 6. POST на httpbin.org/post возвращает отправленное тело
[OK  ] 7. Проверка статуса на httpbin.org/status/404
[OK  ] 8. Меню main.py содержит пункты 1, 2, 3, 0
```

Факты прогона

| Проверка | Результат |
| --- | --- |
| GET dog.ceo | HTTP 200, `status` = `success`, ссылка `https://images.dog.ceo/breeds/...jpg` |
| Страна Italy | `common` = Italy, `capital` = Rome, `population` = 59 554 023, валюта Euro, EUR, €, флаг `https://flagcdn.com/w320/it.png` |
| Страна Germany | `capital` = Berlin, `population` = 83 240 525, площадь 357 114 км² |
| Неизвестная страна | HTTP 404, сообщение «Страна „Zzzzzland“ не найдена в справочнике», трейсбека нет |
| Погода Уфа | `temperature_2m` = −9.4 °C, `relative_humidity_2m` = 71 %, `wind_speed_10m` = 5.4 km/h |
| POST `https://httpbin.org/post` | HTTP 200, поле `json` совпало с отправленным словарём `{'city': 'Ufa', 'lesson': 'VPd01'}` |
| `https://httpbin.org/status/404` | `status_ok` = False, строка «Статус 404. Ошибка сервера, причина: Not Found» |
| `https://restcountries.com/v3.1/name/Italy` | HTTP 200, `success` = False, код `countries.version_deprecated` |

Ручные запросы вне меню выполнялись разовыми скриптами в `%TEMP%` (в репозиторий не входят) по адресам `https://studies.cs.helsinki.fi/restcountries/api/name/italy` (200, JSON формата v3.1), `https://api.first.org/data/v1/countries?limit=3` (200), `https://countriesnow.space/api/v0.1/countries/info?returns=capital,currency` (200), `https://geocoding-api.open-meteo.com/v1/search?name=Ufa&count=1` (200, координаты Уфы 54.74306 и 55.96779).

## Выводы по уроку

1. Адрес из урока `https://restcountries.com/v3.1/name/Italy` больше не отдаёт данные. Сервер отвечает HTTP 200 с телом `{"success": false, "data": null, "errors": [{"code": "countries.version_deprecated"}]}`, а версия v5 требует ключ в заголовке `Authorization`. Код 200 здесь не означает успех, поэтому проверки смотрят и на тело ответа.
2. Зеркало `studies.cs.helsinki.fi/restcountries/api/name/{name}` отдаёт тот же набор полей, что разбирается в уроке (`name.common`, `name.official`, `capital`, `region`, `currencies`, `flags`), и работает без ключа. Имя страны в запросе приводится к нижнему регистру.
3. Погода на open-meteo обходится без ключа, но соединение с `api.open-meteo.com` один раз оборвалось по таймауту `ConnectTimeout`, поэтому `weather_info._request` делает три попытки с паузой 2 секунды.
4. `https://httpbin.org/status/404` возвращает пустое тело и тип `text/html`, так что единственный признак ошибки — код статуса; `requests.reason` даёт текст `Not Found`.
5. `colorama` с `strip=not sys.stdout.isatty()` убирает управляющие последовательности при перенаправлении вывода в файл, поэтому сохранённые тексты в `docs/` читаются без мусора, а в консоли цвета остаются.

## Что сдаётся

Репозиторий <https://github.com/DenSev-ai/API_Start>, ветка `main`, один коммит. Внутри код `main.py`, `http_client.py`, `country_info.py`, `weather_info.py`, `console.py`, `checks.py`, список зависимостей `requirements.txt`, `README.md` и три файла прогонов в `docs/`. Скриншоты не прикладываются, потому что формат сдачи допускает репозиторий вместо скриншотов терминала.

