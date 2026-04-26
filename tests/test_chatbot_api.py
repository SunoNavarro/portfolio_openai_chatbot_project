import os
from unittest.mock import MagicMock, patch

import httpx
from fastapi.testclient import TestClient
from openai import RateLimitError

from app.main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_returns_answer():
    response = client.post("/chat", json={"message": "How much does a chatbot cost?"})
    assert response.status_code == 200

    data = response.json()
    assert "answer" in data
    assert "sources" in data
    assert isinstance(data["sources"], list)


def test_chat_fallback_sets_used_openai_false():
    with patch.dict(os.environ, {"OPENAI_API_KEY": ""}, clear=False):
        response = client.post(
            "/chat",
            json={"message": "How much does a chatbot cost?"},
        )
    assert response.status_code == 200
    assert response.json()["used_openai"] is False


def test_chat_with_customer_name():
    response = client.post(
        "/chat",
        json={"message": "Hi", "customer_name": "Maria"},
    )
    assert response.status_code == 200
    assert response.json()["answer"].startswith("Hi Maria,")


@patch("app.main.generate_answer")
def test_chat_empty_answer_skips_personalization(mock_generate):
    mock_generate.return_value = ("", False)
    response = client.post(
        "/chat",
        json={"message": "Any question here", "customer_name": "Bob"},
    )
    assert response.status_code == 200
    assert response.json()["answer"] == ""


@patch("app.chatbot.OpenAI")
def test_chat_uses_openai_when_key_configured(mock_openai_cls):
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.output_text = "Answer from the model."
    mock_client.responses.create.return_value = mock_resp
    mock_openai_cls.return_value = mock_client

    env = {
        "OPENAI_API_KEY": "sk-test-configured",
        "OPENAI_MODEL": "gpt-4.1-mini",
    }
    with patch.dict(os.environ, env, clear=False):
        response = client.post(
            "/chat",
            json={"message": "What services do you offer?"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["used_openai"] is True
    assert data["answer"] == "Answer from the model."
    mock_client.responses.create.assert_called_once()


@patch("app.chatbot.OpenAI")
def test_chat_falls_back_on_openai_rate_limit(mock_openai_cls):
    request = httpx.Request("POST", "https://api.openai.com/v1/responses")
    response = httpx.Response(
        429,
        request=request,
        json={
            "error": {
                "message": "You exceeded your current quota",
                "type": "insufficient_quota",
                "code": "insufficient_quota",
            }
        },
    )
    exc = RateLimitError("quota", response=response, body=response.json())

    mock_client = MagicMock()
    mock_client.responses.create.side_effect = exc
    mock_openai_cls.return_value = mock_client

    with patch.dict(
        os.environ,
        {"OPENAI_API_KEY": "sk-test", "OPENAI_MODEL": "gpt-4.1-mini"},
        clear=False,
    ):
        r = client.post(
            "/chat",
            json={"message": "How much does a chatbot cost?"},
        )

    assert r.status_code == 200
    data = r.json()
    assert data["used_openai"] is False
    assert "300 EUR" in data["answer"]


def test_lead_capture():
    payload = {
        "name": "Demo Client",
        "email": "client@example.com",
        "message": "I need a chatbot for my website.",
    }

    response = client.post("/leads", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "received"


def test_lead_invalid_email_returns_422():
    payload = {
        "name": "Demo Client",
        "email": "not-an-email",
        "message": "I need a chatbot for my website.",
    }
    response = client.post("/leads", json=payload)
    assert response.status_code == 422


def test_demo_page():
    response = client.get("/demo")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "AI Customer Support" in response.text
