import pytest
from app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path}/t.db")
    return create_app().test_client()


def test_lists_four_books(client):
    assert len(client.get("/books").json) == 4


def test_reserve_and_release_change_copies(client):
    assert client.post("/books/1/reserve").status_code == 200
    assert client.get("/books").json[0]["available"] == 49
    client.post("/books/1/release")
    assert client.get("/books").json[0]["available"] == 50


def test_unknown_book(client):
    assert client.post("/books/99/reserve").status_code == 404


def test_cannot_reserve_when_none_left(client):
    for _ in range(50):
        client.post("/books/2/reserve")
    assert client.post("/books/2/reserve").status_code == 409


def test_ready(client):
    assert client.get("/readyz").json == {"status": "ready"}
