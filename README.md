# Самолёты над страной

Курсовая работа: программа собирает данные о самолётах в воздушном
пространстве выбранной страны. Координаты страны берутся из API
nominatim.openstreetmap.org, самолёты — из API opensky-network.org.
Данные сохраняются в JSON-файл, отфильтрованные и отсортированные
результаты выводятся в консоль.

## Запуск

Нужен Python 3.10+ и интернет.

```
python -m venv .venv
.venv\Scripts\activate        (Windows)
source .venv/bin/activate     (macOS / Linux)

pip install -r requirements.txt
python main.py
```

Меню:

```
1 - самолёты над страной
2 - топ N самолётов по высоте
3 - самолёты по стране регистрации
4 - самолёты в диапазоне высот
5 - все сохранённые самолёты
0 - выход
```

Пункт 1 спрашивает название страны (например, `Spain`), сохраняет самолёты
в `data/aeroplanes.json` и показывает первые 10. Пункт 2 спрашивает N и
выводит топ по высоте (сортировка по убыванию). Пункт 3 принимает одну
или несколько стран через запятую. Пункт 4 принимает диапазон высот
в метрах, например `9000 - 12000`.

Аккаунт OpenSky не обязателен. Если он есть, можно задать переменные
окружения `OPENSKY_USERNAME` и `OPENSKY_PASSWORD`:

```
set OPENSKY_USERNAME=логин          (Windows)
export OPENSKY_USERNAME=логин       (macOS / Linux)
```

## Тесты

```
python -m unittest discover -s tests -v
```

Без установки и интернета. Покрытие (если нужно):

```
pip install coverage
coverage run -m unittest discover -s tests
coverage report -m
```

## Структура

```
aeroplanes_tracker/
├── main.py                 # консольная часть, user_interaction
├── src/
│   ├── aeroplane.py        # класс Aeroplane
│   ├── api.py              # BaseAPI(ABC), AeroplanesAPI
│   ├── services.py         # фильтры и топ-N
│   └── storage.py          # BaseStorage(ABC), JSONSaver
├── tests/
│   ├── test_aeroplane.py
│   ├── test_api.py
│   ├── test_services.py
│   ├── test_storage.py
│   └── test_main.py
├── data/                   # создаётся сама, сюда пишется aeroplanes.json
├── requirements.txt
└── README.md
```

## Классы

- `BaseAPI(ABC)` — абстрактный класс для работы с API. Методы
  `get_boundingbox` и `get_aeroplanes_data` помечены `@abstractmethod`.
  Общий метод `connect` делает запрос, проверяет статус ответа и разбирает
  JSON; ошибки сети превращаются в `ConnectionError`.
- `AeroplanesAPI(BaseAPI)` — подключается к nominatim (координаты страны)
  и opensky (самолёты в прямоугольнике).
- `Aeroplane` — самолёт: `callsign`, `origin_country`, `velocity`,
  `baro_altitude`, `icao24`, `longitude`, `latitude`, `on_ground`.
  Значения проверяются в конструкторе. Сравнение по скорости (`<`, `>`)
  и методы `is_faster_than`, `is_higher_than`.
- `BaseStorage(ABC)` — абстрактный класс для работы с файлами: `add_aeroplane`,
  `get_aeroplanes`, `delete_aeroplane`. `JSONSaver` его реализует.
- `services.py` — фильтр по стране регистрации, фильтр по диапазону высот,
  топ-N по высоте.

## По критериям

- ABC и `@abstractmethod` — `BaseAPI`, `BaseStorage`.
- Атрибуты с типами — у `Aeroplane` 8 атрибутов, аннотации в `__init__`.
- Сравнение — по скорости (`<`, `>`, `is_faster_than`) и по высоте
  (`is_higher_than`); самолёты без данных считаются «меньше».
- JSON — `json.dump`/`json.load`, добавление, поиск по критериям, удаление;
  дубликаты не добавляются, битый файл даёт понятную ошибку.
- Топ N — сортировка по высоте по убыванию, самолёты без высоты не попадают.
- Фильтрация — по стране регистрации (без учёта регистра) и по диапазону
  высот; ошибки ввода (`abc`, перевёрнутый диапазон) дают `ValueError`.
- Тесты — 67 штук, покрытие 97%.

## Ограничения

- Прямоугольник страны может захватывать соседние территории.
- OpenSky может ограничивать анонимные запросы (например, код 429) —
  программа покажет ошибку и продолжит работу.
