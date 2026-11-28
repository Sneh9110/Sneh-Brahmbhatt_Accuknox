# tests - the API call is mocked so these work offline
# run with: python -m unittest test_scores -v

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import requests

import analyze_scores as a


class CleanTests(unittest.TestCase):
    def test_keeps_good_records(self):
        data = [{"name": "Aarav", "score": 78}, {"name": "Diya", "score": 92.5}]
        self.assertEqual(len(a.clean(data)), 2)

    def test_skips_bad_records(self):
        data = [
            {"name": "Ok", "score": 50},
            {"name": "", "score": 70},          # no name
            {"name": "NoScore"},                 # missing score
            {"name": "Text", "score": "80"},     # string, not a number
            {"name": "Bool", "score": True},     # bool sneaks through as int
            {"name": "High", "score": 120},      # out of range
            {"name": "Low", "score": -5},
            "not a dict",
        ]
        with mock.patch("builtins.print"):  # hide the warnings
            result = a.clean(data)
        self.assertEqual([s["name"] for s in result], ["Ok"])


class StatsTests(unittest.TestCase):
    def test_average_high_low(self):
        students = [{"name": "A", "score": 60}, {"name": "B", "score": 90}, {"name": "C", "score": 75}]
        stats = a.calc_stats(students)
        self.assertEqual(stats["average"], 75.0)
        self.assertEqual(stats["count"], 3)
        self.assertEqual(stats["highest"]["name"], "B")
        self.assertEqual(stats["lowest"]["name"], "A")

    def test_average_is_rounded(self):
        students = [{"name": "A", "score": 1}, {"name": "B", "score": 2}, {"name": "C", "score": 2}]
        self.assertEqual(a.calc_stats(students)["average"], 1.67)

    def test_real_data_file(self):
        students = a.clean(a.load_local())
        self.assertEqual(len(students), 10)
        self.assertEqual(a.calc_stats(students)["average"], 76.8)


class FetchTests(unittest.TestCase):
    def test_falls_back_to_local_file(self):
        with mock.patch.object(a.requests, "get", side_effect=requests.ConnectionError("offline")), \
             mock.patch("builtins.print"):
            data = a.get_data()
        self.assertEqual(len(data), 10)

    def test_error_messages_are_short(self):
        resp = mock.Mock(status_code=404)
        self.assertEqual(a.short_reason(requests.HTTPError(response=resp)), "HTTP 404")
        self.assertEqual(a.short_reason(requests.ConnectTimeout()), "request timed out")
        self.assertEqual(a.short_reason(requests.ConnectionError("long urllib3 stuff...")),
                         "could not connect, check your internet")
        self.assertEqual(a.short_reason(ValueError("bad json")), "response was not valid JSON")

    def test_uses_api_when_it_works(self):
        fake = mock.Mock()
        fake.json.return_value = [{"name": "FromApi", "score": 40}]
        with mock.patch.object(a.requests, "get", return_value=fake), mock.patch("builtins.print"):
            data = a.get_data()
        self.assertEqual(data[0]["name"], "FromApi")


class ChartTests(unittest.TestCase):
    def test_chart_file_is_created(self):
        students = [{"name": "A", "score": 60}, {"name": "B", "score": 90}]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "chart.png"
            with mock.patch("builtins.print"):
                a.make_chart(students, a.calc_stats(students), save_to=out)
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
