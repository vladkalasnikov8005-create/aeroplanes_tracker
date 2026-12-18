import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

import main
from src.aeroplane import Aeroplane


class TestMain(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "aeroplanes.json")
        self.saver = main.JSONSaver(self.path)
        self.saver.add_aeroplane(Aeroplane("CALL1", "Spain", 150.0, 8000.0, "abc123"))
        self.saver.add_aeroplane(Aeroplane("CALL2", "France", 250.0, 12000.0, "abc124"))

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_program(self, answers, api=None):
        api = api or Mock()
        output = io.StringIO()

        def fake_input(text=""):
            return answers.pop(0)

        with patch.object(main, "JSONSaver", return_value=self.saver), \
                patch.object(main, "AeroplanesAPI", return_value=api), \
                patch("builtins.input", fake_input):
            with redirect_stdout(output):
                main.user_interaction()
        return output.getvalue()

    def test_exit(self):
        output = self.run_program(["0"])
        self.assertIn("Программа завершена", output)

    def test_unknown_item(self):
        output = self.run_program(["9", "0"])
        self.assertIn("Такого пункта нет", output)

    def test_show_all(self):
        output = self.run_program(["5", "0"])
        self.assertIn("CALL1", output)
        self.assertIn("CALL2", output)

    def test_top_n(self):
        output = self.run_program(["2", "1", "0"])
        self.assertIn("CALL2", output)
        self.assertNotIn("1. CALL1", output)

    def test_top_n_bad_number(self):
        output = self.run_program(["2", "abc", "0"])
        self.assertIn("Ошибка", output)

    def test_filter_by_country(self):
        output = self.run_program(["3", "Spain", "0"])
        self.assertIn("CALL1", output)
        self.assertNotIn("CALL2", output)

    def test_filter_by_altitude(self):
        output = self.run_program(["4", "1000 - 9000", "0"])
        self.assertIn("CALL1", output)
        self.assertNotIn("CALL2", output)

    def test_load_aeroplanes(self):
        api = Mock()
        api.get_aeroplanes.return_value = [[
            "abc999", "NEW1 ", "Spain", 0, 0, 10.0, 45.0, 7000.0, False, 200.0,
            0, 0.0, None, None, None, False, 0,
        ]]
        output = self.run_program(["1", "Spain", "0"], api)
        self.assertIn("Найдено самолётов: 1", output)
        self.assertIn("Сохранено новых записей: 1", output)
        self.assertIn("NEW1", output)

    def test_load_empty_country(self):
        output = self.run_program(["1", " ", "0"])
        self.assertIn("Ошибка", output)

    def test_load_api_error(self):
        api = Mock()
        api.get_aeroplanes.side_effect = ConnectionError("нет сети")
        output = self.run_program(["1", "Spain", "0"], api)
        self.assertIn("нет сети", output)

    def test_show_empty_file(self):
        saver = main.JSONSaver(os.path.join(self.temp_dir.name, "empty.json"))
        self.saver = saver
        output = self.run_program(["5", "0"])
        self.assertIn("Самолёты не найдены", output)


if __name__ == "__main__":
    unittest.main()
