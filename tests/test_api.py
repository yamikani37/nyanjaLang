import pytest

from api import MAX_CODE_BYTES, create_app
from nyanja.lexer import KEYWORDS


@pytest.fixture
def client():
    return create_app().test_client()


def test_run_success(client):
    res = client.post("/api/run", json={"code": "lembani 1 + 1;"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["output"] == "2\n"
    assert body["errors"] == ""
    assert body["line"] is None
    assert isinstance(body["ms"], int)


def test_run_user_error_is_still_200(client):
    res = client.post("/api/run", json={"code": "lembani 1;\nlembani y;"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["output"] == "1\n"
    assert "`y`" in body["errors"]
    assert body["line"] == 2


def test_run_infinite_loop_is_friendly(client):
    res = client.post("/api/run", json={"code": "pamene choonadi { }"})
    assert res.status_code == 200
    assert "took too long" in res.get_json()["errors"]


@pytest.mark.parametrize("payload", [None, {}, {"code": 5}, ["lembani 1;"]])
def test_run_rejects_bad_requests(client, payload):
    res = client.post("/api/run", json=payload) if payload is not None else client.post("/api/run", data="nope")
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_run_rejects_huge_code(client):
    res = client.post("/api/run", json={"code": "x" * (MAX_CODE_BYTES + 1)})
    assert res.status_code == 400


def test_run_needs_post(client):
    assert client.get("/api/run").status_code == 405


def test_keywords(client):
    res = client.get("/api/keywords")
    assert res.status_code == 200
    body = res.get_json()
    words = {row["word"] for row in body["keywords"]}
    assert words == set(KEYWORDS)
    assert body["version"]
    row = next(r for r in body["keywords"] if r["word"] == "pamene")
    assert row == {"word": "pamene", "type": "WHILE", "en": "while", "ready": True}


def test_unknown_api_route_is_json_404(client):
    res = client.get("/api/nothing")
    assert res.status_code == 404
    assert "error" in res.get_json()
