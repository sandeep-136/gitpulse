import pytest
from fastapi.testclient import TestClient

from app import main
from app.github_client import RateLimited, UserNotFound
from tests.fixtures import PROFILE, REPOS


class FakeClient:
    def __init__(self, mode="ok"):
        self.mode = mode

    def get_user(self, username):
        if self.mode == "missing":
            raise UserNotFound(username)
        if self.mode == "limited":
            raise RateLimited("17:00")
        return PROFILE

    def get_repos(self, username):
        return REPOS

    def get_events(self, username):
        return []


@pytest.fixture
def api(monkeypatch):
    def make(mode):
        monkeypatch.setattr(main, "client", FakeClient(mode))
        return TestClient(main.app)
    return make


def test_health(api):
    resp = api("ok").get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_analyze_ok(api):
    resp = api("ok").get("/api/analyze/octodev")
    assert resp.status_code == 200
    data = resp.json()
    assert data["profile"]["login"] == "octodev"
    assert data["summary"]["total_stars"] == 40
    assert data["languages"]["own_repos_counted"] == 4
    assert data["top_repos"][0]["name"] == "beta"
    assert data["activity"]["total_events"] == 0
    assert "window_note" in data["activity"]


def test_analyze_not_found(api):
    resp = api("missing").get("/api/analyze/nobody")
    assert resp.status_code == 404
    assert "nobody" in resp.json()["detail"]


def test_analyze_rate_limited(api):
    resp = api("limited").get("/api/analyze/octodev")
    assert resp.status_code == 503
    assert "rate limit" in resp.json()["detail"].lower()


def test_analyze_invalid_username(api):
    resp = api("ok").get("/api/analyze/" + "x" * 60)
    assert resp.status_code == 400


def test_index_served(api):
    resp = api("ok").get("/")
    assert resp.status_code == 200
    assert "GitPulse" in resp.text


def test_cache_roundtrip(tmp_path):
    from app.cache import TTLCache

    cache = TTLCache(db_path=tmp_path / "c.db", ttl_seconds=60)
    assert cache.get("k") is None
    cache.set("k", {"a": 1})
    assert cache.get("k") == {"a": 1}
    cache.ttl_seconds = -1
    assert cache.get("k") is None


def test_health_exposes_commit(api, monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abc123")
    resp = api("ok").get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["commit"] == "abc123"
