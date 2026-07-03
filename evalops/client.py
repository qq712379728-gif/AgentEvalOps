"""Pure HTTP adapters for AgentEvalOps.

This module calls target Agent services that expose POST /chat.
It should not know anything about graders, runners, or reports.
"""

import json
from pathlib import Path
from typing import Any

from evalops.models import AgentResponse

try:
    import requests
except ModuleNotFoundError:
    requests: Any = None


def post_chat(
    base_url: str,
    payload: dict,
    session=None,
    timeout=(3.0, 30.0),
) -> dict:
    http_session = session if session is not None else requests.Session()
    url = f"{base_url.rstrip('/')}/chat"
    resp = http_session.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def save_raw_response(path: str, record: dict) -> None:
    pass


class LocalMockClient:
    def ask(self, question: str) -> AgentResponse:
        route = "ticket_agent" if "关闭工单" in question else "support_agent"
        return AgentResponse(
            answer="请在知识库中确认账号身份后重置 VPN 密码。",
            route=route,
            tools_used=[],
            citations=["kb/vpn.md"],
        )
