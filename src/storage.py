import json
from abc import ABC, abstractmethod
from pathlib import Path

from src.aeroplane import Aeroplane


class BaseStorage(ABC):
    """Абстрактный класс для работы с файлами."""

    @abstractmethod
    def add_aeroplane(self, aeroplane):
        """Добавить самолёт в файл"""

    @abstractmethod
    def get_aeroplanes(self, **criteria):
        """Получить самолёты из файла по критериям"""

    @abstractmethod
    def delete_aeroplane(self, aeroplane):
        """Удалить самолёт из файла"""


class JSONSaver(BaseStorage):
    """Сохраняет информацию о самолётах в JSON-файл."""

    def __init__(self, filename="data/aeroplanes.json"):
        self.filename = Path(filename)
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        if not self.filename.exists():
            self._write([])

    def _read(self):
        try:
            with open(self.filename, encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError:
            raise ValueError(f"Файл {self.filename} повреждён")
        if not isinstance(data, list):
            raise ValueError(f"Файл {self.filename} должен содержать список")
        return data

    def _write(self, data):
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def add_aeroplane(self, aeroplane):
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Добавить можно только объект Aeroplane")
        data = self._read()
        record = aeroplane.to_dict()
        if record not in data:
            data.append(record)
            self._write(data)

    def add_aeroplanes(self, aeroplanes):
        data = self._read()
        added = 0
        for aeroplane in aeroplanes:
            if not isinstance(aeroplane, Aeroplane):
                raise TypeError("Добавить можно только объект Aeroplane")
            record = aeroplane.to_dict()
            if record not in data:
                data.append(record)
                added += 1
        if added:
            self._write(data)
        return added

    def get_aeroplanes(self, **criteria):
        for key in criteria:
            if key not in Aeroplane.FIELDS:
                raise ValueError(f"Неизвестное поле: {key}")
        aeroplanes = []
        for record in self._read():
            try:
                aeroplane = Aeroplane.from_dict(record)
            except (TypeError, ValueError):
                continue
            if all(getattr(aeroplane, key) == value for key, value in criteria.items()):
                aeroplanes.append(aeroplane)
        return aeroplanes

    def delete_aeroplane(self, aeroplane):
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Удалить можно только объект Aeroplane")
        data = self._read()
        left = [
            record for record in data
            if not (record.get("icao24") == aeroplane.icao24
                    and record.get("callsign") == aeroplane.callsign)
        ]
        if len(left) != len(data):
            self._write(left)
