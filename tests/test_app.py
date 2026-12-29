from fastapi.testclient import TestClient

from app.main import app

# TestClient calls the app directly in Python, so no server has to be running.
client = TestClient(app)


def test_docs_page_loads():
    response = client.get("/docs")

    assert response.status_code == 200

def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}