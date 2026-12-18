from abc import ABC, abstractmethod

import requests


class BaseAPI(ABC):
    """Абстрактный класс для работы с API."""

    def __init__(self, timeout: int = 20):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "aeroplanes-coursework/1.0"})

    def connect(self, url, params, auth=None):
        try:
            response = self.session.get(url, params=params, timeout=self.timeout, auth=auth)
            response.raise_for_status()
        except requests.RequestException as error:
            raise ConnectionError(f"Не удалось подключиться к {url}: {error}") from error
        try:
            return response.json()
        except ValueError as error:
            raise ValueError(f"Сервис {url} вернул ответ не в формате JSON") from error

    @abstractmethod
    def get_boundingbox(self, country):
        """Координаты страны"""

    @abstractmethod
    def get_aeroplanes_data(self, bbox):
        """Данные о самолётах в прямоугольнике"""


class AeroplanesAPI(BaseAPI):
    """Класс для работы с nominatim.openstreetmap.org и opensky-network.org."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENSKY_URL = "https://opensky-network.org/api/states/all"

    def __init__(self, timeout: int = 20, username=None, password=None):
        super().__init__(timeout)
        self.username = username
        self.password = password

    def get_boundingbox(self, country):
        if not isinstance(country, str) or not country.strip():
            raise ValueError("Название страны не может быть пустым")
        params = {"q": country.strip(), "format": "jsonv2", "limit": 1}
        data = self.connect(self.NOMINATIM_URL, params)
        if not data:
            raise ValueError(f"Страна {country} не найдена")
        bbox = data[0].get("boundingbox")
        if not bbox or len(bbox) != 4:
            raise ValueError("Nominatim не вернул координаты страны")
        # порядок в ответе Nominatim: юг, север, запад, восток
        south, north, west, east = map(float, bbox)
        return south, north, west, east

    def get_aeroplanes_data(self, bbox):
        south, north, west, east = bbox
        params = {"lamin": south, "lamax": north, "lomin": west, "lomax": east}
        auth = None
        if self.username and self.password:
            auth = (self.username, self.password)
        data = self.connect(self.OPENSKY_URL, params, auth=auth)
        if not isinstance(data, dict):
            raise ValueError("Неожиданный ответ OpenSky")
        return data.get("states") or []

    def get_aeroplanes(self, country):
        bbox = self.get_boundingbox(country)
        return self.get_aeroplanes_data(bbox)
