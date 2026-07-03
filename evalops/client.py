"""Pure HTTP adapters for AgentEvalOps.

This module calls target Agent services that expose POST /chat.
It should not know anything about graders, runners, or reports.
"""

import json
from pathlib import Path
from typing import Any

from evalops.models import AgentResponse


class _FallbackRequestException(Exception):
    pass


class _FallbackHTTPError(_FallbackRequestException):
    pass


class _FallbackRequests:
    class exceptions:
        RequestException = _FallbackRequestException
        HTTPError = _FallbackHTTPError


try:
    import requests
except ModuleNotFoundError:
    requests: Any = _FallbackRequests()
    _REQUESTS_AVAILABLE = False
else:
    _REQUESTS_AVAILABLE = True


class AgentClientError(RuntimeError):
    pass


class AgentResponseJSONError(AgentClientError):
    pass


def post_chat(
    base_url: str,
    payload: dict,
    session=None,
    timeout=(3.0, 30.0),
) -> dict:
    url = f"{base_url.rstrip('/')}/chat"
    if session is None:
        if not _REQUESTS_AVAILABLE:
            raise AgentClientError(
                f"POST {url} failed with ModuleNotFoundError: requests package is not installed"
            )
        http_session = requests.Session()
    else:
        http_session = session

    try:
        resp = http_session.post(url, json=payload, timeout=timeout)
        resp.raise_for_status()
    except requests.exceptions.RequestException as exc:
        raise AgentClientError(
            f"POST {url} failed with {exc.__class__.__name__}: {exc}"
        ) from exc

    try:
        return resp.json()
    except ValueError as exc:
        status_code = getattr(resp, "status_code", "unknown")
        text = getattr(resp, "text", "")
        preview = str(text)[:300]
        raise AgentResponseJSONError(
            f"POST {url} returned invalid JSON; status_code={status_code}; body={preview}"
        ) from exc


def save_raw_response(path: str, record: dict) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False))
        file.write("\n")


class LocalMockClient:
    def ask(self, question: str) -> AgentResponse:
        route = "ticket_agent" if "关闭工单" in question else "support_agent"
        return AgentResponse(
            answer="请在知识库中确认账号身份后重置 VPN 密码。",
            route=route,
            tools_used=[],
            citations=["kb/vpn.md"],
        )
