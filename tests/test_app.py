import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_index_default(client):
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["message"] == "Hello from Dockerized Flask CI/CD Demo!"
    assert data["version"] == "v1.0.0"
    assert data["track"] == "stable"
    assert data["env"] == "production"
    assert "hostname" in data


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data == {"status": "healthy", "version": "v1.0.0", "track": "stable"}


def test_api_info(client):
    resp = client.get("/api/info")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["service"] == "flask-cicd-demo"
    assert data["version"] == "v1.0.0"
    assert data["track"] == "stable"
    assert "python_version" in data
    assert "timestamp" in data


@pytest.mark.parametrize(
    "op,a,b,expected",
    [
        ("add", 10, 5, 15),
        ("sub", 10, 5, 5),
        ("mul", 10, 5, 50),
        ("div", 10, 4, 2.5),
    ],
)
def test_calculate_valid(client, op, a, b, expected):
    resp = client.post("/api/calculate", json={"a": a, "b": b, "op": op})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["result"] == expected
    assert data["op"] == op
    assert data["version"] == "v1.0.0"


def test_calculate_div_by_zero(client):
    resp = client.post("/api/calculate", json={"a": 10, "b": 0, "op": "div"})
    assert resp.status_code == 400
    assert "zero" in resp.get_json()["error"].lower()


def test_calculate_invalid_op(client):
    resp = client.post("/api/calculate", json={"a": 10, "b": 2, "op": "pow"})
    assert resp.status_code == 400
    assert "op" in resp.get_json()["error"]


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {"a": "10", "b": 2, "op": "add"},
        {"a": True, "b": 2, "op": "add"},
        {"a": 10, "op": "add"},
    ],
)
def test_calculate_invalid_payload(client, payload):
    if payload is None:
        resp = client.post("/api/calculate", data="not-json", content_type="application/json")
    else:
        resp = client.post("/api/calculate", json=payload)
    assert resp.status_code == 400


def test_custom_version_and_track_env(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "v2.0.0-canary")
    monkeypatch.setenv("DEPLOY_TRACK", "canary")
    monkeypatch.setenv("DEPLOY_ENV", "staging")
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        resp = test_client.get("/")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["version"] == "v2.0.0-canary"
        assert data["track"] == "canary"
        assert data["env"] == "staging"
