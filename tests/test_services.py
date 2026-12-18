import unittest

from src.aeroplane import Aeroplane
from src.services import (
    filter_by_altitude,
    filter_by_country,
    get_top_aeroplanes,
    parse_altitude_range,
)


class TestServices(unittest.TestCase):
    def setUp(self):
        self.planes = [
            Aeroplane("A", "Spain", 100.0, 5000.0, "a1"),
            Aeroplane("B", "France", 300.0, 12000.0, "b1"),
            Aeroplane("C", "Spain", 200.0, 8000.0, "c1"),
            Aeroplane("D", "Italy", None, None, "d1"),
        ]

    def test_filter_by_country(self):
        result = filter_by_country(self.planes, ["Spain"])
        self.assertEqual([plane.callsign for plane in result], ["A", "C"])

    def test_filter_by_country_registr_not_case(self):
        result = filter_by_country(self.planes, ["spain ", "FRANCE"])
        self.assertEqual([plane.callsign for plane in result], ["A", "B", "C"])

    def test_filter_by_country_empty(self):
        self.assertEqual(len(filter_by_country(self.planes, [])), 4)
        self.assertEqual(filter_by_country(self.planes, ["Japan"]), [])

    def test_parse_altitude_range(self):
        self.assertEqual(parse_altitude_range("3000 - 12000"), (3000.0, 12000.0))

    def test_parse_altitude_range_errors(self):
        with self.assertRaises(ValueError):
            parse_altitude_range("3000")
        with self.assertRaises(ValueError):
            parse_altitude_range("низко - высоко")
        with self.assertRaises(ValueError):
            parse_altitude_range("12000 - 3000")

    def test_filter_by_altitude(self):
        result = filter_by_altitude(self.planes, "5000 - 10000")
        self.assertEqual([plane.callsign for plane in result], ["A", "C"])

    def test_filter_by_altitude_skips_none(self):
        result = filter_by_altitude(self.planes, "0 - 100000")
        self.assertEqual(len(result), 3)

    def test_top_aeroplanes(self):
        result = get_top_aeroplanes(self.planes, 2)
        self.assertEqual([plane.callsign for plane in result], ["B", "C"])

    def test_top_aeroplanes_sorted_desc(self):
        result = get_top_aeroplanes(self.planes, 10)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0].baro_altitude, 12000.0)
        self.assertEqual(result[-1].baro_altitude, 5000.0)

    def test_top_aeroplanes_zero(self):
        self.assertEqual(get_top_aeroplanes(self.planes, 0), [])

    def test_top_aeroplanes_negative(self):
        with self.assertRaises(ValueError):
            get_top_aeroplanes(self.planes, -1)


if __name__ == "__main__":
    unittest.main()
