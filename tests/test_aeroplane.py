import unittest

from src.aeroplane import Aeroplane


class TestAeroplane(unittest.TestCase):
    def setUp(self):
        self.plane = Aeroplane("TEST1", "Spain", 200.0, 9000.0, "abc123")
        self.other = Aeroplane("TEST2", "France", 250.0, 11000.0, "abc124")

    def test_create_aeroplane(self):
        self.assertEqual(self.plane.callsign, "TEST1")
        self.assertEqual(self.plane.origin_country, "Spain")
        self.assertEqual(self.plane.velocity, 200.0)
        self.assertEqual(self.plane.baro_altitude, 9000.0)
        self.assertEqual(self.plane.icao24, "abc123")
        self.assertFalse(self.plane.on_ground)

    def test_attributes_types(self):
        self.assertIsInstance(self.plane.callsign, str)
        self.assertIsInstance(self.plane.origin_country, str)
        self.assertIsInstance(self.plane.velocity, float)
        self.assertIsInstance(self.plane.baro_altitude, float)
        self.assertIsInstance(self.plane.icao24, str)

    def test_empty_country(self):
        with self.assertRaises(ValueError):
            Aeroplane("TEST1", "   ", 200.0, 9000.0)

    def test_wrong_types(self):
        with self.assertRaises(TypeError):
            Aeroplane(123, "Spain", 200.0, 9000.0)
        with self.assertRaises(TypeError):
            Aeroplane("TEST1", "Spain", "fast", 9000.0)
        with self.assertRaises(TypeError):
            Aeroplane("TEST1", "Spain", 200.0, "high")

    def test_negative_values(self):
        with self.assertRaises(ValueError):
            Aeroplane("TEST1", "Spain", -10.0, 9000.0)
        with self.assertRaises(ValueError):
            Aeroplane("TEST1", "Spain", 200.0, -100.0)

    def test_coordinates(self):
        with self.assertRaises(ValueError):
            Aeroplane("TEST1", "Spain", 200.0, 9000.0, latitude=100.0)
        with self.assertRaises(ValueError):
            Aeroplane("TEST1", "Spain", 200.0, 9000.0, longitude=200.0)
        plane = Aeroplane("TEST1", "Spain", 200.0, 9000.0, latitude=55.0, longitude=37.0)
        self.assertEqual(plane.latitude, 55.0)

    def test_none_values(self):
        plane = Aeroplane("TEST1", "Spain", None, None)
        self.assertIsNone(plane.velocity)
        self.assertIsNone(plane.baro_altitude)

    def test_compare_speed(self):
        self.assertTrue(self.plane < self.other)
        self.assertTrue(self.other > self.plane)
        self.assertFalse(self.other < self.plane)

    def test_compare_speed_with_none(self):
        empty = Aeroplane("TEST3", "Italy", None, None)
        self.assertTrue(empty < self.plane)
        self.assertTrue(self.plane > empty)
        self.assertFalse(empty > self.plane)

    def test_compare_with_wrong_type(self):
        self.assertIs(self.plane.__lt__("text"), NotImplemented)
        self.assertIs(self.plane.__gt__(5), NotImplemented)

    def test_is_faster_than(self):
        self.assertTrue(self.other.is_faster_than(self.plane))
        self.assertFalse(self.plane.is_faster_than(self.other))

    def test_is_higher_than(self):
        self.assertTrue(self.other.is_higher_than(self.plane))
        self.assertFalse(self.plane.is_higher_than(self.other))

    def test_compare_methods_with_wrong_type(self):
        with self.assertRaises(TypeError):
            self.plane.is_faster_than("text")
        with self.assertRaises(TypeError):
            self.plane.is_higher_than("text")

    def test_to_dict_and_from_dict(self):
        data = self.plane.to_dict()
        self.assertEqual(data["callsign"], "TEST1")
        plane = Aeroplane.from_dict(data)
        self.assertEqual(plane.velocity, self.plane.velocity)
        self.assertEqual(plane.origin_country, self.plane.origin_country)

    def test_from_state_vector(self):
        state = [
            "abc123", "CALL1 ", "Spain", 0, 0,
            10.5, 45.5, 8000.0, False, 180.0,
            0, 0.0, None, 9000.0, "7000", False, 0,
        ]
        plane = Aeroplane.from_state_vector(state)
        self.assertEqual(plane.callsign, "CALL1")
        self.assertEqual(plane.origin_country, "Spain")
        self.assertEqual(plane.velocity, 180.0)
        self.assertEqual(plane.baro_altitude, 8000.0)
        self.assertEqual(plane.latitude, 45.5)

    def test_cast_to_object_list(self):
        good = [
            "abc123", "CALL1 ", "Spain", 0, 0,
            10.5, 45.5, 8000.0, False, 180.0,
            0, 0.0, None, 9000.0, "7000", False, 0,
        ]
        bad = ["abc123", None, "Spain"]
        planes = Aeroplane.cast_to_object_list([good, bad])
        self.assertEqual(len(planes), 1)
        self.assertEqual(planes[0].callsign, "CALL1")

    def test_str(self):
        text = str(self.plane)
        self.assertIn("TEST1", text)
        self.assertIn("Spain", text)
        self.assertIn("200.0 м/с", text)
        self.assertIn("9000.0 м", text)


if __name__ == "__main__":
    unittest.main()
