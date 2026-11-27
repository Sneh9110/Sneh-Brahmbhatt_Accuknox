# Gets book data from Open Library and cleans it up.
# API docs: https://openlibrary.org/dev/docs/api/search
# (picked this one because it's free and doesn't need an API key)

from dataclasses import dataclass
from typing import Optional

import requests

API_URL = "https://openlibrary.org/search.json"

# only ask for the fields I actually use, otherwise the response is huge
FIELDS = "key,title,author_name,first_publish_year"

TIMEOUT = 15  # seconds


class ApiError(Exception):
    pass


@dataclass
class Book:
    api_id: str      # open library key like "/works/OL45804W"
    title: str
    author: str
    publication_year: Optional[int]


def fetch_raw(query, limit=20):
    params = {
        "q": query,
        "fields": FIELDS,
        "limit": limit,
    }

    try:
        resp = requests.get(API_URL, params=params, timeout=TIMEOUT,
                            headers={"User-Agent": "books-api-demo/1.0"})
    except requests.Timeout:
        raise ApiError(f"request timed out after {TIMEOUT}s")
    except requests.RequestException as e:
        raise ApiError(f"could not reach API: {e}")

    if resp.status_code != 200:
        raise ApiError(f"API returned HTTP {resp.status_code}")

    try:
        return resp.json()
    except ValueError:
        raise ApiError("API did not return valid JSON")


def parse_books(data):
    docs = data.get("docs")
    if not isinstance(docs, list):
        raise ApiError("response is missing the 'docs' list")

    books = []
    for doc in docs:
        if not isinstance(doc, dict):
            continue

        key = doc.get("key")
        title = (doc.get("title") or "").strip()

        # some results come back with no title, not much point saving those
        if not key or not title:
            continue

        # author_name is a list, a book can have more than one author
        authors = []
        for name in doc.get("author_name") or []:
            if isinstance(name, str) and name.strip():
                authors.append(name.strip())

        if authors:
            author = ", ".join(authors)
        else:
            author = "Unknown"

        year = to_year(doc.get("first_publish_year"))

        books.append(Book(api_id=key, title=title, author=author, publication_year=year))

    return books


def fetch_books(query, limit=20):
    return parse_books(fetch_raw(query, limit))


def to_year(value):
    # year is usually an int but I've seen it missing, so be careful here
    try:
        year = int(value)
    except (TypeError, ValueError):
        return None

    if year <= 0 or year > 2100:
        return None
    return year
