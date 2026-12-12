from fastapi.testclient import TestClient

from src.app import app


client = TestClient(app)


def test_home_page_contains_chat_form():
    response = client.get("/")

    assert response.status_code == 200
    assert "Scam Filter" in response.text
    assert 'id="message-input"' in response.text


def test_static_javascript_is_served():
    response = client.get("/static/app.js")

    assert response.status_code == 200
    assert "fetch(" in response.text
