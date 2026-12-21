"""Web service: the page students see. Calls the catalog and loans services."""
import os

import requests
from flask import Flask, redirect, render_template, request, url_for

from metrics import add_metrics

CATALOG_URL = os.getenv("CATALOG_URL", "http://catalog:5001")
LOANS_URL = os.getenv("LOANS_URL", "http://loans:5002")


def create_app():
    app = Flask(__name__)
    add_metrics(app, "web")

    @app.get("/")
    def home():
        books, loans, error = [], [], None
        try:
            books = requests.get(f"{CATALOG_URL}/books", timeout=5).json()
            loans = requests.get(f"{LOANS_URL}/loans", timeout=5).json()
        except requests.RequestException:
            error = "A service is not available right now"
        titles = {b["id"]: b["title"] for b in books}
        return render_template("index.html", books=books, loans=loans, titles=titles,
                               message=request.args.get("message"), error=error,
                               version=os.getenv("APP_VERSION", "dev"))

    @app.post("/borrow")
    def borrow():
        payload = {"student": request.form.get("student", ""),
                   "book_id": request.form.get("book_id", type=int)}
        reply = requests.post(f"{LOANS_URL}/loans", json=payload, timeout=5)
        message = "Book borrowed" if reply.status_code == 201 else reply.json().get("error")
        return redirect(url_for("home", message=message))

    @app.post("/return/<loan_id>")
    def give_back(loan_id):
        reply = requests.post(f"{LOANS_URL}/loans/{loan_id}/return", timeout=5)
        message = "Book returned" if reply.ok else "Could not return the book"
        return redirect(url_for("home", message=message))

    @app.get("/version")
    def version():
        return {"version": os.getenv("APP_VERSION", "dev")}

    return app
