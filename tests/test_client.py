import json

import pytest

from evalops.client import (
    AgentClientError,
    AgentResponseJSONError,
    post_chat,
    requests,
    save_raw_response,
)


class DummyResp:
    status_code = 200
    text = '{"answer": "ok"}'

    def raise_for_status(self):
        return None

    def json(self):
        return {
            "answer": "ok",
            "route": "support_agent",
            "tools_used": [],
            "citations": [],
            "refused": False,
        }


class DummySession:
    def post(self, url, json, timeout):
        assert url == "http://localhost:8000/chat"
        assert "message" in json
        assert timeout == (3.0, 30.0)
        return DummyResp()


def test_post_chat_success():
    data = post_chat("http://localhost:8000", {"message": "hi"}, session=DummySession())

    assert data["answer"] == "ok"


class DummyResp500:
    status_code = 500
    text = "server error"

    def raise_for_status(self):
        raise requests.exceptions.HTTPError("500 Server Error")

    def json(self):
        raise AssertionError("json() should not be called for HTTP errors")


class DummySession500:
    def post(self, url, json, timeout):
        return DummyResp500()


def test_post_chat_wraps_http_error():
    with pytest.raises(AgentClientError) as exc:
        post_chat("http://localhost:8000", {"message": "hi"}, session=DummySession500())

    message = str(exc.value)
    assert "/chat" in message
    assert "HTTPError" in message or "500" in message


class DummyRespInvalidJSON:
    status_code = 200
    text = "not json response body"

    def raise_for_status(self):
        return None

    def json(self):
        raise ValueError("No JSON object could be decoded")


class DummySessionInvalidJSON:
    def post(self, url, json, timeout):
        return DummyRespInvalidJSON()


def test_post_chat_wraps_invalid_json_response():
    with pytest.raises(AgentResponseJSONError) as exc:
        post_chat("http://localhost:8000", {"message": "hi"}, session=DummySessionInvalidJSON())

    message = str(exc.value)
    assert "/chat" in message
    assert "invalid JSON" in message or "JSON" in message
    assert "not json response body" in message


def test_save_raw_response_appends_jsonl(tmp_path):
    raw_path = tmp_path / "raw_responses" / "responses.jsonl"

    save_raw_response(str(raw_path), {"case_id": "Q001", "response": {"answer": "ok"}})
    save_raw_response(str(raw_path), {"case_id": "Q002", "response": {"answer": "可以"}})

    assert raw_path.exists()
    lines = raw_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2

    records = [json.loads(line) for line in lines]
    assert records[0]["case_id"] == "Q001"
    assert records[1]["response"]["answer"] == "可以"
