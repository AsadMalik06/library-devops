import app as web_app
import pytest


class Reply:
    ok = True
    status_code = 201

    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


@pytest.fixture
def client(monkeypatch):
    def fake_get(url, **kwargs):
        if url.endswith("/books"):
            return Reply([{"id": 1, "title": "Clean Code", "author": "Martin", "available": 3}])
        return Reply([])

    monkeypatch.setattr(web_app.requests, "get", fake_get)
    monkeypatch.setattr(web_app.requests, "post", lambda *a, **k: Reply({}))
    return web_app.create_app().test_client()


def test_home_shows_books(client):
    assert b"Clean Code" in client.get("/").data


def test_borrow_redirects_with_message(client):
    reply = client.post("/borrow", data={"student": "Ali", "book_id": "1"})
    assert reply.status_code == 302
    assert "borrowed" in reply.location


def test_metrics_exposed(client):
    client.get("/")
    assert b"http_requests_total" in client.get("/metrics").data
