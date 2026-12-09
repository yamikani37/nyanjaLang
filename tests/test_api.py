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


class FakeEnv:
    def __init__(self, **values):
        self.__dict__.update(values)


def test_web_step_limit_defaults_to_free_plan_budget(client):
    from api import DEFAULT_WEB_MAX_STEPS
    # Counting to 1000 takes ~7000 steps: too many for the free-plan default.
    res = client.post("/api/run", json={"code": "i = 0; pamene i < 1000 { i += 1; }"})
    errors = res.get_json()["errors"]
    assert "took too long" in errors
    assert f"{DEFAULT_WEB_MAX_STEPS:,} steps" in errors


def test_examples_fit_in_the_web_step_limit(client):
    from pathlib import Path
    for path in (Path(__file__).parent.parent / "public" / "examples").glob("*.ny"):
        res = client.post("/api/run", json={"code": path.read_text(encoding="utf-8")})
        assert res.get_json()["errors"] == "", path.name


def test_max_steps_var_from_worker_env_raises_the_limit(client):
    env = {"workers.env": FakeEnv(MAX_STEPS="1000000")}
    res = client.post("/api/run", json={"code": "i = 0; pamene i < 1000 { i += 1; }"}, environ_overrides=env)
    assert res.get_json()["errors"] == ""
    res = client.get("/api/keywords", environ_overrides=env)
    assert res.get_json()["max_steps"] == 1_000_000


def test_bad_max_steps_var_falls_back_to_default(client):
    from api import DEFAULT_WEB_MAX_STEPS
    res = client.get("/api/keywords", environ_overrides={"workers.env": FakeEnv(MAX_STEPS="lots")})
    assert res.get_json()["max_steps"] == DEFAULT_WEB_MAX_STEPS
