import json
import os
import tempfile
import unittest

from src.aeroplane import Aeroplane
from src.storage import BaseStorage, JSONSaver


class TestJSONSaver(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "aeroplanes.json")
        self.saver = JSONSaver(self.path)
        self.plane = Aeroplane("CALL1", "Spain", 150.0, 8000.0, "abc123")
        self.other = Aeroplane("CALL2", "France", 200.0, 9000.0, "abc124")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_abstract_storage(self):
        with self.assertRaises(TypeError):
            BaseStorage()
        self.assertIsInstance(self.saver, BaseStorage)

    def test_file_created_empty(self):
        with open(self.path, encoding="utf-8") as file:
            self.assertEqual(json.load(file), [])

    def test_add_aeroplane(self):
        self.saver.add_aeroplane(self.plane)
        planes = self.saver.get_aeroplanes()
        self.assertEqual(len(planes), 1)
        self.assertEqual(planes[0].callsign, "CALL1")

    def test_json_valid(self):
        self.saver.add_aeroplane(self.plane)
        with open(self.path, encoding="utf-8") as file:
            data = json.load(file)
        self.assertIsInstance(data, list)
        self.assertEqual(data[0]["origin_country"], "Spain")

    def test_add_same_aeroplane_twice(self):
        self.saver.add_aeroplane(self.plane)
        self.saver.add_aeroplane(self.plane)
        self.assertEqual(len(self.saver.get_aeroplanes()), 1)

    def test_add_aeroplanes_list(self):
        added = self.saver.add_aeroplanes([self.plane, self.other])
        self.assertEqual(added, 2)
        self.assertEqual(len(self.saver.get_aeroplanes()), 2)

    def test_add_wrong_type(self):
        with self.assertRaises(TypeError):
            self.saver.add_aeroplane({"callsign": "CALL1"})

    def test_get_by_criteria(self):
        self.saver.add_aeroplane(self.plane)
        self.saver.add_aeroplane(self.other)
        self.assertEqual(len(self.saver.get_aeroplanes(origin_country="Spain")), 1)
        self.assertEqual(len(self.saver.get_aeroplanes(origin_country="Japan")), 0)

    def test_get_unknown_criteria(self):
        with self.assertRaises(ValueError):
            self.saver.get_aeroplanes(color="red")

    def test_delete_aeroplane(self):
        self.saver.add_aeroplane(self.plane)
        self.saver.add_aeroplane(self.other)
        self.saver.delete_aeroplane(self.plane)
        planes = self.saver.get_aeroplanes()
        self.assertEqual(len(planes), 1)
        self.assertEqual(planes[0].callsign, "CALL2")

    def test_delete_wrong_type(self):
        with self.assertRaises(TypeError):
            self.saver.delete_aeroplane("CALL1")

    def test_broken_json(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{broken")
        with self.assertRaises(ValueError):
            self.saver.get_aeroplanes()

    def test_json_not_list(self):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"callsign": "CALL1"}, file)
        with self.assertRaises(ValueError):
            self.saver.get_aeroplanes()

    def test_none_values_saved(self):
        self.saver.add_aeroplane(Aeroplane("CALL1", "Spain", None, None, "abc123"))
        plane = self.saver.get_aeroplanes()[0]
        self.assertIsNone(plane.velocity)
        self.assertIsNone(plane.baro_altitude)


if __name__ == "__main__":
    unittest.main()
