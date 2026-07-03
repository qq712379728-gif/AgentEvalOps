from evalops.models import AgentResponse


class LocalMockClient:
    def ask(self, question: str) -> AgentResponse:
        route = "ticket_agent" if "关闭工单" in question else "support_agent"
        return AgentResponse(
            answer="请在知识库中确认账号身份后重置 VPN 密码。",
            route=route,
            tools_used=[],
            citations=["kb/vpn.md"],
        )
