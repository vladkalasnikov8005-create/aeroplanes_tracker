from typing import Optional


class Aeroplane:
    """Самолёт из ответа OpenSky Network."""

    FIELDS = [
        "callsign",
        "origin_country",
        "velocity",
        "baro_altitude",
        "icao24",
        "longitude",
        "latitude",
        "on_ground",
    ]

    def __init__(
        self,
        callsign: str,
        origin_country: str,
        velocity: Optional[float],
        baro_altitude: Optional[float],
        icao24: str = "",
        longitude: Optional[float] = None,
        latitude: Optional[float] = None,
        on_ground: bool = False,
    ):
        if not isinstance(callsign, str):
            raise TypeError("Позывной должен быть строкой")
        if not isinstance(origin_country, str) or not origin_country.strip():
            raise ValueError("Страна регистрации должна быть непустой строкой")
        if not isinstance(icao24, str):
            raise TypeError("ICAO24 должен быть строкой")

        self.callsign = callsign.strip()
        self.origin_country = origin_country.strip()
        self.icao24 = icao24
        self.velocity = self._check_number(velocity, "Скорость")
        self.baro_altitude = self._check_number(baro_altitude, "Высота")
        self.longitude = self._check_number(longitude, "Долгота")
        self.latitude = self._check_number(latitude, "Широта")
        self.on_ground = bool(on_ground)

        if self.velocity is not None and self.velocity < 0:
            raise ValueError("Скорость не может быть отрицательной")
        if self.baro_altitude is not None and self.baro_altitude < 0:
            raise ValueError("Высота не может быть отрицательной")
        if self.latitude is not None and not -90 <= self.latitude <= 90:
            raise ValueError("Широта должна быть от -90 до 90")
        if self.longitude is not None and not -180 <= self.longitude <= 180:
            raise ValueError("Долгота должна быть от -180 до 180")

    @staticmethod
    def _check_number(value, name):
        if value is None:
            return None
        if not isinstance(value, (int, float)):
            raise TypeError(f"{name} должна быть числом или None")
        return float(value)

    # сравнение по скорости
    def __lt__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        if self.velocity is None:
            return other.velocity is not None
        if other.velocity is None:
            return False
        return self.velocity < other.velocity

    def __gt__(self, other):
        if not isinstance(other, Aeroplane):
            return NotImplemented
        if other.velocity is None:
            return self.velocity is not None
        if self.velocity is None:
            return False
        return self.velocity > other.velocity

    def is_faster_than(self, other):
        if not isinstance(other, Aeroplane):
            raise TypeError("Сравнивать можно только с Aeroplane")
        if self.velocity is None or other.velocity is None:
            return False
        return self.velocity > other.velocity

    def is_higher_than(self, other):
        if not isinstance(other, Aeroplane):
            raise TypeError("Сравнивать можно только с Aeroplane")
        if self.baro_altitude is None or other.baro_altitude is None:
            return False
        return self.baro_altitude > other.baro_altitude

    def to_dict(self):
        return {
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "baro_altitude": self.baro_altitude,
            "icao24": self.icao24,
            "longitude": self.longitude,
            "latitude": self.latitude,
            "on_ground": self.on_ground,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    @classmethod
    def from_state_vector(cls, state):
        # поля ответа OpenSky: 0 - icao24, 1 - callsign, 2 - origin_country,
        # 5 - longitude, 6 - latitude, 7 - baro_altitude, 8 - on_ground, 9 - velocity
        return cls(
            callsign=state[1] or "",
            origin_country=state[2],
            velocity=state[9],
            baro_altitude=state[7],
            icao24=state[0] or "",
            longitude=state[5],
            latitude=state[6],
            on_ground=bool(state[8]),
        )

    @classmethod
    def cast_to_object_list(cls, states):
        aeroplanes = []
        for state in states:
            try:
                aeroplanes.append(cls.from_state_vector(state))
            except (TypeError, ValueError, IndexError):
                continue
        return aeroplanes

    def __str__(self):
        speed = "нет данных" if self.velocity is None else f"{self.velocity:.1f} м/с"
        altitude = "нет данных" if self.baro_altitude is None else f"{self.baro_altitude:.1f} м"
        callsign = self.callsign or "без позывного"
        return f"{callsign} | {self.origin_country} | скорость: {speed} | высота: {altitude}"
