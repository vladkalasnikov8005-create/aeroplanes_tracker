import unittest
from unittest.mock import Mock, patch

import requests

from src.api import AeroplanesAPI, BaseAPI

BBOX = [{"boundingbox": ["36.0", "43.79", "-9.30", "4.33"]}]
STATES = [["abc123", "CALL1 ", "Spain", 0, 0, 1.0, 2.0, 5000.0, False, 150.0,
           0, 0.0, None, None, None, False, 0]]


def make_response(json_data):
    response = Mock()
    response.json.return_value = json_data
    return response


class TestAPI(unittest.TestCase):
    def test_base_api_is_abstract(self):
        with self.assertRaises(TypeError):
            BaseAPI()

    @patch("src.api.requests.Session.get")
    def test_get_boundingbox(self, mock_get):
        mock_get.return_value = make_response(BBOX)
        api = AeroplanesAPI()
        bbox = api.get_boundingbox("Spain")
        self.assertEqual(bbox, (36.0, 43.79, -9.30, 4.33))

    @patch("src.api.requests.Session.get")
    def test_get_boundingbox_params(self, mock_get):
        mock_get.return_value = make_response(BBOX)
        api = AeroplanesAPI()
        api.get_boundingbox("Spain")
        url = mock_get.call_args[0][0]
        params = mock_get.call_args[1]["params"]
        self.assertEqual(url, "https://nominatim.openstreetmap.org/search")
        self.assertEqual(params["q"], "Spain")

    def test_get_boundingbox_empty_country(self):
        api = AeroplanesAPI()
        with self.assertRaises(ValueError):
            api.get_boundingbox(" ")

    @patch("src.api.requests.Session.get")
    def test_get_boundingbox_not_found(self, mock_get):
        mock_get.return_value = make_response([])
        api = AeroplanesAPI()
        with self.assertRaises(ValueError):
            api.get_boundingbox("Atlantis")

    @patch("src.api.requests.Session.get")
    def test_get_boundingbox_bad_response(self, mock_get):
        mock_get.return_value = make_response([{"error": "нет координат"}])
        api = AeroplanesAPI()
        with self.assertRaises(ValueError):
            api.get_boundingbox("Spain")

    @patch("src.api.requests.Session.get")
    def test_get_aeroplanes_data(self, mock_get):
        mock_get.return_value = make_response({"time": 1, "states": STATES})
        api = AeroplanesAPI()
        states = api.get_aeroplanes_data((36.0, 43.79, -9.30, 4.33))
        self.assertEqual(len(states), 1)
        params = mock_get.call_args[1]["params"]
        self.assertEqual(params, {"lamin": 36.0, "lamax": 43.79, "lomin": -9.30, "lomax": 4.33})

    @patch("src.api.requests.Session.get")
    def test_get_aeroplanes_data_none_states(self, mock_get):
        mock_get.return_value = make_response({"time": 1, "states": None})
        api = AeroplanesAPI()
        self.assertEqual(api.get_aeroplanes_data((0, 1, 0, 1)), [])

    @patch("src.api.requests.Session.get")
    def test_get_aeroplanes_data_bad_answer(self, mock_get):
        mock_get.return_value = make_response(["не словарь"])
        api = AeroplanesAPI()
        with self.assertRaises(ValueError):
            api.get_aeroplanes_data((0, 1, 0, 1))

    def test_get_aeroplanes_data_bad_bbox(self):
        api = AeroplanesAPI()
        with self.assertRaises(ValueError):
            api.get_aeroplanes_data((1, 2, 3))

    @patch("src.api.requests.Session.get")
    def test_get_aeroplanes(self, mock_get):
        mock_get.side_effect = [make_response(BBOX), make_response({"states": STATES})]
        api = AeroplanesAPI()
        states = api.get_aeroplanes("Spain")
        self.assertEqual(len(states), 1)
        self.assertEqual(mock_get.call_count, 2)

    @patch("src.api.requests.Session.get")
    def test_connect_error(self, mock_get):
        mock_get.side_effect = requests.ConnectionError("нет сети")
        api = AeroplanesAPI()
        with self.assertRaises(ConnectionError):
            api.get_boundingbox("Spain")

    @patch("src.api.requests.Session.get")
    def test_http_error(self, mock_get):
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("429")
        mock_get.return_value = response
        api = AeroplanesAPI()
        with self.assertRaises(ConnectionError):
            api.get_boundingbox("Spain")

    @patch("src.api.requests.Session.get")
    def test_bad_json(self, mock_get):
        response = Mock()
        response.json.side_effect = ValueError("не JSON")
        mock_get.return_value = response
        api = AeroplanesAPI()
        with self.assertRaises(ValueError):
            api.get_boundingbox("Spain")


if __name__ == "__main__":
    unittest.main()
