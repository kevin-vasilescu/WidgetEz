"""HTTP API tests with the mock provider; no network."""

from fastapi.testclient import TestClient

from droplet_api.ratelimit import RateLimiter
from droplet_api.server import create_app
from droplet_api.validator import validate


def client(limit: int = 20) -> TestClient:
    return TestClient(create_app(limiter=RateLimiter(limit=limit)))


def gen(c: TestClient, prompt: str, **extra: object) -> object:
    return c.post("/v1/widgets/generate", json={"prompt": prompt, **extra})


def test_healthz() -> None:
    assert client().get("/healthz").json()["status"] == "ok"


def test_validate_valid_and_invalid() -> None:
    c = client()
    bad = {"schema": 2, "name": "T", "family": "small", "background": "surface",
           "root": {"type": "webview"}}
    body = c.post("/v1/widgets/validate", json={"spec": bad}).json()
    assert body["valid"] is False
    assert [(e["code"], e["path"]) for e in body["errors"]] == [
        ("E_UNKNOWN_TYPE", "root.type"), ("E_SCHEMA_VERSION", "schema")]
    ok = {"schema": 1, "name": "Tiny", "family": "small", "background": "surface",
          "root": {"type": "text", "text": "{{percent}}"}}
    assert c.post("/v1/widgets/validate", json={"spec": ok}).json() == {"valid": True, "errors": []}


def test_generate_keywords() -> None:
    c = client()
    for prompt in ("minimal dark number widget", "a progress bar", "something unusual"):
        res = gen(c, prompt)
        data = res.json()  # type: ignore[attr-defined]
        assert res.status_code == 200  # type: ignore[attr-defined]
        assert data["provider"] == "mock" and data["attempts"] == 1
        assert validate(data["spec"]) == []
        assert data["spec"]["name"] == prompt.capitalize()[:40]


def test_generate_rejects_bad_input() -> None:
    c = client()
    assert gen(c, "x" * 501).status_code == 422  # type: ignore[attr-defined]
    assert gen(c, "\x00\x01  ").status_code == 422  # type: ignore[attr-defined]
    assert gen(c, "ok", family="huge").status_code == 422  # type: ignore[attr-defined]
    assert c.post("/v1/widgets/generate", json={"prompt": 5}).status_code == 422


def test_rate_limit_21st_request() -> None:
    c = client()
    codes = [gen(c, "hello").status_code for _ in range(21)]  # type: ignore[attr-defined]
    assert codes[:20] == [200] * 20 and codes[20] == 429
