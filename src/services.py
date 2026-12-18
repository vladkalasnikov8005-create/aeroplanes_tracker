def filter_by_country(aeroplanes, countries):
    """Оставляет самолёты, зарегистрированные в указанных странах."""
    countries = [country.strip().lower() for country in countries if country.strip()]
    if not countries:
        return aeroplanes
    return [
        aeroplane for aeroplane in aeroplanes
        if aeroplane.origin_country.lower() in countries
    ]


def parse_altitude_range(text):
    """Разбирает строку вида '3000 - 12000' в пару чисел."""
    parts = text.split("-")
    if len(parts) != 2:
        raise ValueError("Диапазон высот задаётся так: 3000 - 12000")
    try:
        low = float(parts[0].strip())
        high = float(parts[1].strip())
    except ValueError:
        raise ValueError("Границы диапазона должны быть числами")
    if low > high:
        raise ValueError("Начало диапазона больше конца")
    return low, high


def filter_by_altitude(aeroplanes, altitude_range):
    """Оставляет самолёты, высота которых входит в диапазон."""
    low, high = parse_altitude_range(altitude_range)
    return [
        aeroplane for aeroplane in aeroplanes
        if aeroplane.baro_altitude is not None and low <= aeroplane.baro_altitude <= high
    ]


def get_top_aeroplanes(aeroplanes, top_n):
    """Топ-N самолётов по высоте, по убыванию."""
    if top_n < 0:
        raise ValueError("Количество самолётов не может быть отрицательным")
    with_altitude = [a for a in aeroplanes if a.baro_altitude is not None]
    with_altitude.sort(key=lambda a: a.baro_altitude, reverse=True)
    return with_altitude[:top_n]
