import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import security

client = TestClient(app)
AUTH = ("reviewer", "test-only-password-1234")


@pytest.fixture(autouse=True)
def production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SUPPLYAXIS_OPERATOR_USER", AUTH[0])
    monkeypatch.setenv("SUPPLYAXIS_OPERATOR_PASSWORD", AUTH[1])
    security._chat_requests.clear()
    yield
    security._chat_requests.clear()


def test_public_health():
    assert client.get('/api/health').status_code == 200


def test_requires_login():
    response = client.get('/docs')
    assert response.status_code == 401
    assert 'Basic' in response.headers['www-authenticate']
    assert client.get('/api/shipments').status_code == 401


def test_authenticated_access():
    assert client.get('/docs', auth=AUTH).status_code == 200


def test_wrong_password():
    assert client.get('/docs', auth=('reviewer', 'incorrect')).status_code == 401


def test_missing_configuration(monkeypatch):
    monkeypatch.delenv('SUPPLYAXIS_OPERATOR_PASSWORD')
    assert client.get('/docs').status_code == 503


def test_cross_origin_mutation():
    assert client.post('/api/copilot/chat', auth=AUTH, headers={'Origin':'https://other.example'}, json={}).status_code == 403


def test_copilot_rate_limit():
    for _ in range(5):
        assert client.post('/api/copilot/chat', auth=AUTH, json={}).status_code == 422
    assert client.post('/api/copilot/chat', auth=AUTH, json={}).status_code == 429
