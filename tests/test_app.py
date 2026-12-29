def test_docs_page_loads(client):
    response = client.get("/docs")

    assert response.status_code == 200


def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
