"""Loans service: records who borrowed which book. Talks to the catalog service."""
import os
import uuid

import requests
from flask import Flask, jsonify, request
from sqlalchemy import text

from db import connect
from metrics import add_metrics

SCHEMA = """CREATE TABLE IF NOT EXISTS loans (
    id VARCHAR(36) PRIMARY KEY,
    book_id INTEGER NOT NULL,
    student VARCHAR(60) NOT NULL,
    returned INTEGER NOT NULL DEFAULT 0)"""

CATALOG_URL = os.getenv("CATALOG_URL", "http://catalog:5001")


def create_app():
    app = Flask(__name__)
    add_metrics(app, "loans")
    engine = connect(SCHEMA)

    @app.get("/loans")
    def list_loans():
        with engine.connect() as con:
            rows = con.execute(text(
                "SELECT id, book_id, student FROM loans WHERE returned = 0 LIMIT 20")).mappings()
            return jsonify([dict(r) for r in rows])

    @app.post("/loans")
    def borrow():
        data = request.get_json(silent=True) or {}
        student = str(data.get("student", "")).strip()[:60]
        book_id = data.get("book_id")
        if not student or not isinstance(book_id, int):
            return {"error": "student and book_id are required"}, 400
        reply = requests.post(f"{CATALOG_URL}/books/{book_id}/reserve", timeout=5)
        if reply.status_code != 200:
            return reply.json(), reply.status_code
        loan_id = str(uuid.uuid4())
        with engine.begin() as con:
            con.execute(text("INSERT INTO loans (id, book_id, student) VALUES (:i, :b, :s)"),
                        {"i": loan_id, "b": book_id, "s": student})
        return {"id": loan_id, "book_id": book_id, "student": student}, 201

    @app.post("/loans/<loan_id>/return")
    def give_back(loan_id):
        with engine.begin() as con:
            row = con.execute(text("SELECT book_id FROM loans WHERE id = :i"),
                              {"i": loan_id}).first()
            changed = con.execute(text(
                "UPDATE loans SET returned = 1 WHERE id = :i AND returned = 0"),
                {"i": loan_id}).rowcount
        if not changed:
            return {"error": "loan not found"}, 404
        requests.post(f"{CATALOG_URL}/books/{row[0]}/release", timeout=5)
        return {"ok": True}

    @app.get("/readyz")
    def readyz():
        with engine.connect() as con:
            con.execute(text("SELECT 1"))
        return {"status": "ready"}

    return app
