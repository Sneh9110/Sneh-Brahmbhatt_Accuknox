# PS1.1 - get books from the Open Library API, save them in sqlite, show them
#
# how to use:
#   python fetch_books.py                     (fetches "python" books and prints them)
#   python fetch_books.py fetch tolkien -n 30
#   python fetch_books.py list --search dune --sort publication_year --desc
#   python fetch_books.py serve               (web page on http://127.0.0.1:5000)

import argparse
import sys
from pathlib import Path

import api_client
import db


def shorten(text, n):
    if len(text) <= n:
        return text
    return text[:n - 3] + "..."


def print_table(rows):
    if not rows:
        print("(no matching books)")
        return

    headers = ["Title", "Author", "Year"]
    table = []
    for r in rows:
        year = str(r["publication_year"]) if r["publication_year"] else "-"
        table.append([shorten(r["title"], 50), shorten(r["author"], 30), year])

    # each column is as wide as its longest value
    widths = []
    for i in range(len(headers)):
        longest = max(len(row[i]) for row in table)
        widths.append(max(len(headers[i]), longest))

    fmt = "  ".join("{:<" + str(w) + "}" for w in widths)

    print(fmt.format(*headers))
    print("  ".join("-" * w for w in widths))
    for row in table:
        print(fmt.format(*row))
    print(f"\n{len(rows)} book(s)")


def fetch_cmd(args):
    print(f'Fetching up to {args.limit} books for "{args.query}" from Open Library...')

    try:
        books = api_client.fetch_books(args.query, args.limit)
    except api_client.ApiError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if len(books) == 0:
        print(f'No books found for "{args.query}". Nothing stored.')
        return 0

    with db.open_db(args.db) as conn:
        new, updated = db.save_books(conn, books)
        print(f"Stored {len(books)} books ({new} new, {updated} updated) in {args.db}\n")
        print_table(db.list_books(conn))

    return 0


def list_cmd(args):
    with db.open_db(args.db) as conn:
        rows = db.list_books(conn, search=args.search, sort=args.sort, descending=args.desc)
    print_table(rows)
    return 0


def serve_cmd(args):
    from web import create_app  # only need flask for this one
    print(f"Open http://127.0.0.1:{args.port} in your browser (Ctrl+C to stop)")
    app = create_app(args.db)
    app.run(host="127.0.0.1", port=args.port)
    return 0


def main(argv=None):
    # windows uses cp1252 when output is piped, which crashed on a japanese
    # title (murakami search). forcing utf-8 fixes it
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Books API -> SQLite -> display")
    parser.add_argument("--db", type=Path, default=db.DEFAULT_DB_PATH)
    sub = parser.add_subparsers(dest="command")

    fetch_p = sub.add_parser("fetch", help="get books from the API and save them")
    fetch_p.add_argument("query", nargs="?", default="python")
    fetch_p.add_argument("-n", "--limit", type=int, default=20)
    fetch_p.set_defaults(func=fetch_cmd)

    list_p = sub.add_parser("list", help="show the books already saved")
    list_p.add_argument("--search")
    list_p.add_argument("--sort", choices=sorted(db.SORTABLE), default="title")
    list_p.add_argument("--desc", action="store_true")
    list_p.set_defaults(func=list_cmd)

    serve_p = sub.add_parser("serve", help="start the web page")
    serve_p.add_argument("--port", type=int, default=5000)
    serve_p.set_defaults(func=serve_cmd)

    args = parser.parse_args(argv)

    # no command given -> just do a default fetch
    if args.command is None:
        args = parser.parse_args(["--db", str(args.db), "fetch"])

    if args.command == "fetch" and not (1 <= args.limit <= 100):
        parser.error("--limit must be between 1 and 100")

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
