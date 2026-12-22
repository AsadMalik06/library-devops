"""Catalog service: knows the books and how many copies are free."""
from flask import Flask, jsonify
from sqlalchemy import text

from db import connect
from metrics import add_metrics

SCHEMA = """CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    author VARCHAR(100) NOT NULL,
    available INTEGER NOT NULL)"""

BOOKS = [
    (1, "Clean Code", "Robert C. Martin", 50),
    (2, "The DevOps Handbook", "Gene Kim", 50),
    (3, "Kubernetes in Action", "Marko Luksa", 50),
    (4, "Site Reliability Engineering", "Betsy Beyer", 50),
]


def seed(con):
    if con.execute(text("SELECT COUNT(*) FROM books")).scalar() == 0:
        con.execute(text("INSERT INTO books VALUES (:i, :t, :a, :n)"),
                    [{"i": i, "t": t, "a": a, "n": n} for i, t, a, n in BOOKS])


def create_app():
    app = Flask(__name__)
    add_metrics(app, "catalog")
    engine = connect(SCHEMA, seed)

    def change_copies(book_id, step):
        with engine.begin() as con:
            changed = con.execute(
                text("UPDATE books SET available = available + :s "
                     "WHERE id = :i AND available + :s >= 0"),
                {"s": step, "i": book_id}).rowcount
            exists = con.execute(text("SELECT 1 FROM books WHERE id = :i"),
                                 {"i": book_id}).first()
        if changed:
            return {"ok": True}
        if exists:
            return {"error": "no copies left"}, 409
        return {"error": "book not found"}, 404

    @app.get("/books")
    def books():
        with engine.connect() as con:
            rows = con.execute(text("SELECT * FROM books ORDER BY id")).mappings()
            return jsonify([dict(r) for r in rows])

    @app.post("/books/<int:book_id>/reserve")
    def reserve(book_id):
        return change_copies(book_id, -1)

    @app.post("/books/<int:book_id>/release")
    def release(book_id):
        return change_copies(book_id, 1)

    @app.get("/readyz")
    def readyz():
        with engine.connect() as con:
            con.execute(text("SELECT 1"))
        return {"status": "ready"}

    return app
