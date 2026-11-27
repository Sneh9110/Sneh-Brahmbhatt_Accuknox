# PS1.1 - Books API -> SQLite

Task was to get a list of books (title, author, publication year) from a REST API, store
them in a local SQLite database and show them in some simple interface.

I used the **Open Library** search API (`https://openlibrary.org/search.json`). It's free,
doesn't need an API key, and returns JSON with exactly the fields I needed.

## Files

| file | what it does |
|---|---|
| `api_client.py` | calls the API and turns the JSON into a list of `Book` objects |
| `db.py` | creates the `books` table, saves books, reads them back |
| `fetch_books.py` | the main script (command line) |
| `web.py` + `templates/index.html` | small Flask web page |
| `test_books.py` | unit tests |

## How it works

1. `fetch_books.py fetch <something>` calls the API with that search term
2. the JSON response has a `docs` list - for each one I take the `key`, `title`,
   `author_name` and `first_publish_year`
3. those get saved into `books.db`. The Open Library `key` is UNIQUE in the table, so if I
   fetch the same book twice it updates the old row instead of adding a duplicate
4. then it prints everything that's in the table

The web page does the same thing but in the browser, plus you can filter and sort by
clicking the column headers.

## Running it

From the repo root:

```
pip install -r requirements.txt

python ps1_1_books_api/fetch_books.py
python ps1_1_books_api/fetch_books.py fetch tolkien -n 30
python ps1_1_books_api/fetch_books.py list --search lutz --sort publication_year --desc
python ps1_1_books_api/fetch_books.py serve
```

The first one just fetches "python" books by default. `serve` starts the web page at
http://127.0.0.1:5000 (Ctrl+C to stop).

Tests (these don't call the real API, I mocked it):

```
cd ps1_1_books_api
python -m unittest test_books -v
```

## Example output

```
Fetching up to 8 books for "python" from Open Library...
Stored 8 books (8 new, 0 updated) in ...\ps1_1_books_api\books.db

Title                                  Author                          Year
-------------------------------------  ------------------------------  ----
Automate the Boring Stuff with Python  Al Sweigart                     2015
Black Hat Python                       Justin Seitz, Tim Arnold        2014
Core Python Programming                R. Nageswara Rao                2016
Fluent Python                          Luciano Ramalho                 2015
Learning Python                        Mark Lutz, David Ascher         1999
...
```

If you run the same command again it says `(0 new, 8 updated)` - no duplicates.

## Problems I ran into / edge cases

- Some results don't have a title or an author, or the year is missing. No title -> skipped,
  no author -> "Unknown", no year -> NULL (shows as "-" and goes to the bottom when sorting).
- If the API is down / times out / returns something weird, you get an error message
  instead of a crash.
- Searching for something that doesn't exist just says "No books found", nothing is saved.
- `-n` has to be between 1 and 100.
- Searching for Murakami crashed the CLI on Windows when the output was piped, because of
  the Japanese author names (cp1252 encoding). Fixed it by forcing utf-8 on stdout.
- Typing `%` in the search matched every book (it's a wildcard in SQL LIKE), so I escape it now.
- For sorting I couldn't use a `?` parameter for the column name, so the column has to be
  one of a fixed list. Everything else in the SQL uses parameters.
- `books.db` is in `.gitignore`, it gets created the first time you run the script.
