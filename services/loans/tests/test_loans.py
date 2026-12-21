import app as loans_app
import pytest


class Reply:
    def __init__(self, code):
        self.status_code = code

    def json(self):
        return {"error": "no copies left"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path}/t.db")
    monkeypatch.setattr(loans_app.requests, "post", lambda *a, **k: Reply(200))
    return loans_app.create_app().test_client()


def test_borrow_then_return(client):
    loan = client.post("/loans", json={"student": "Ali", "book_id": 1})
    assert loan.status_code == 201
    assert len(client.get("/loans").json) == 1
    assert client.post(f"/loans/{loan.json['id']}/return").status_code == 200
    assert client.get("/loans").json == []


def test_missing_name_is_rejected(client):
    assert client.post("/loans", json={"book_id": 1}).status_code == 400


def test_return_unknown_loan(client):
    assert client.post("/loans/nothing/return").status_code == 404


def test_no_copies(client, monkeypatch):
    monkeypatch.setattr(loans_app.requests, "post", lambda *a, **k: Reply(409))
    assert client.post("/loans", json={"student": "Ali", "book_id": 1}).status_code == 409
