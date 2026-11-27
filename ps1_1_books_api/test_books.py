# tests - none of these hit the real API, fetch_raw gets mocked
# run with: python -m unittest test_books -v

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import api_client
import db
from web import create_app

SAMPLE = {"docs": [
    {"key": "/works/OL1W", "title": "Dune", "author_name": ["Frank Herbert"], "first_publish_year": 1965},
    {"key": "/works/OL2W", "title": "Good Omens", "author_name": ["Terry Pratchett", "Neil Gaiman"]},
    {"key": "/works/OL3W", "title": "  "},        # blank title, should get skipped
    {"title": "No key"},                            # no key, should get skipped
    {"key": "/works/OL4W", "title": "Odd Year", "first_publish_year": "abc"},
]}


class ParseTests(unittest.TestCase):
    def test_parse_cleans_records(self):
        books = api_client.parse_books(SAMPLE)
        titles = [b.title for b in books]
        self.assertEqual(titles, ["Dune", "Good Omens", "Odd Year"])
        self.assertEqual(books[1].author, "Terry Pratchett, Neil Gaiman")
        self.assertIsNone(books[1].publication_year)
        self.assertEqual(books[2].author, "Unknown")
        self.assertIsNone(books[2].publication_year)

    def test_bad_payload_raises(self):
        with self.assertRaises(api_client.ApiError):
            api_client.parse_books({"nope": 1})


class DbTests(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect(":memory:")

    def test_upsert_and_query(self):
        books = api_client.parse_books(SAMPLE)
        self.assertEqual(db.save_books(self.conn, books), (3, 0))
        self.assertEqual(db.save_books(self.conn, books), (0, 3))  # same books again, no dupes
        self.assertEqual(db.count_books(self.conn), 3)

        hits = db.list_books(self.conn, search="gaiman")
        self.assertEqual([r["title"] for r in hits], ["Good Omens"])

        rows = db.list_books(self.conn, sort="publication_year")
        years = [r["publication_year"] for r in rows]
        self.assertEqual(years, [1965, None, None])  # nulls go last

    def test_wildcards_are_literal(self):
        db.save_books(self.conn, api_client.parse_books(SAMPLE))
        self.assertEqual(db.list_books(self.conn, search="%"), [])
        self.assertEqual(len(db.list_books(self.conn, search="Dune")), 1)

    def test_sort_injection_ignored(self):
        db.save_books(self.conn, api_client.parse_books(SAMPLE))
        rows = db.list_books(self.conn, sort="title; DROP TABLE books")
        self.assertEqual(len(rows), 3)


class WebTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app = create_app(Path(self.tmp.name) / "t.db")
        self.client = app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_fetch_then_display(self):
        with mock.patch.object(api_client, "fetch_raw", return_value=SAMPLE):
            r = self.client.post("/fetch", data={"query": "x", "limit": "5"}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Dune", r.data)
        self.assertIn(b"3 new", r.data)

    def test_api_error_is_shown(self):
        with mock.patch.object(api_client, "fetch_raw", side_effect=api_client.ApiError("down")):
            r = self.client.post("/fetch", data={"query": "x"}, follow_redirects=True)
        self.assertIn(b"Fetch failed: down", r.data)


if __name__ == "__main__":
    unittest.main()
