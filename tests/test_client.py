from evalops.client import post_chat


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
