# small flask app so you can fetch + look at the books in a browser

from flask import Flask, flash, redirect, render_template, request, url_for

import api_client
import db


def create_app(db_path=db.DEFAULT_DB_PATH):
    app = Flask(__name__)
    app.secret_key = "local-demo-only"  # flash() needs this. fine for running locally
    app.config["DB_PATH"] = db_path

    @app.route("/")
    def index():
        search = request.args.get("q", "").strip()
        sort = request.args.get("sort", "title")
        desc = request.args.get("dir") == "desc"

        with db.open_db(app.config["DB_PATH"]) as conn:
            books = db.list_books(conn, search=search or None, sort=sort, descending=desc)
            total = db.count_books(conn)

        return render_template("index.html", books=books, total=total,
                               search=search, sort=sort, desc=desc)

    @app.route("/fetch", methods=["POST"])
    def fetch():
        query = request.form.get("query", "").strip()

        try:
            limit = int(request.form.get("limit", 20))
        except ValueError:
            limit = 20
        # keep it between 1 and 100
        if limit < 1:
            limit = 1
        if limit > 100:
            limit = 100

        if not query:
            flash("Enter a search term to fetch books.", "error")
            return redirect(url_for("index"))

        try:
            books = api_client.fetch_books(query, limit)
        except api_client.ApiError as e:
            flash(f"Fetch failed: {e}", "error")
            return redirect(url_for("index"))

        if not books:
            flash(f'No books found for "{query}".', "error")
            return redirect(url_for("index"))

        with db.open_db(app.config["DB_PATH"]) as conn:
            new, updated = db.save_books(conn, books)

        flash(f'Fetched {len(books)} books for "{query}": {new} new, {updated} updated.', "ok")
        # show the newest ones first, otherwise the books you just fetched
        # get lost somewhere in the middle of the alphabetical list
        return redirect(url_for("index", sort="fetched_at", dir="desc"))

    @app.route("/clear", methods=["POST"])
    def clear():
        with db.open_db(app.config["DB_PATH"]) as conn:
            db.clear_books(conn)
        flash("Database cleared.", "ok")
        return redirect(url_for("index"))

    return app
