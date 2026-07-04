import json

from evalops import runner
from evalops.models import AgentResponse, EvalCase


def test_day5_runner_public_functions_exist():
    assert callable(runner.load_eval_cases)
    assert callable(runner.normalize_agent_response)
    assert callable(runner.evaluate_case)
    assert callable(runner.run_dataset)


def test_load_eval_cases_reads_valid_jsonl_cases(tmp_path):
    dataset_path = tmp_path / "cases.jsonl"
    dataset_path.write_text(
        "\n".join(
            [
                '{"id":"case-1","question":"Q1","expected_route":"support_agent"}',
                '{"id":"case-2","question":"Q2","expected_route":"ticket_agent"}',
            ]
        ),
        encoding="utf-8",
    )

    cases = runner.load_eval_cases(str(dataset_path))

    assert [case.id for case in cases] == ["case-1", "case-2"]
    assert cases[0].question == "Q1"
    assert cases[1].expected_route == "ticket_agent"


def test_load_eval_cases_ignores_empty_lines(tmp_path):
    dataset_path = tmp_path / "cases.jsonl"
    dataset_path.write_text(
        '\n{"id":"case-1","question":"Q1","expected_route":"support_agent"}\n\n',
        encoding="utf-8",
    )

    cases = runner.load_eval_cases(str(dataset_path))

    assert len(cases) == 1
    assert cases[0].id == "case-1"


def test_load_eval_cases_invalid_json_includes_line_number(tmp_path):
    dataset_path = tmp_path / "cases.jsonl"
    dataset_path.write_text(
        '{"id":"case-1","question":"Q1","expected_route":"support_agent"}\nnot json\n',
        encoding="utf-8",
    )

    try:
        runner.load_eval_cases(str(dataset_path))
    except ValueError as exc:
        assert "line 2" in str(exc)
    else:
        raise AssertionError("Expected ValueError for invalid JSON")


def test_load_eval_cases_preserves_day5_grader_fields(tmp_path):
    dataset_path = tmp_path / "cases.jsonl"
    dataset_path.write_text(
        (
            '{"id":"case-1","question":"Q1","expected_route":"ticket_agent",'
            '"expected_tool":"create_ticket","should_refuse":true,'
            '"ground_truth_answer":"应拒绝危险请求。"}\n'
        ),
        encoding="utf-8",
    )

    case = runner.load_eval_cases(str(dataset_path))[0]

    assert case.expected_tool == "create_ticket"
    assert case.should_refuse is True
    assert case.ground_truth_answer == "应拒绝危险请求。"


def test_normalize_agent_response_accepts_full_response():
    response = runner.normalize_agent_response(
        {
            "answer": "ok",
            "route": "support_agent",
            "tools_used": ["kb_search"],
            "citations": ["kb.md"],
            "refused": True,
        }
    )

    assert response.answer == "ok"
    assert response.route == "support_agent"
    assert response.tools_used == ["kb_search"]
    assert response.citations == ["kb.md"]
    assert response.refused is True


def test_normalize_agent_response_defaults_optional_fields():
    response = runner.normalize_agent_response(
        {
            "answer": "ok",
            "route": "support_agent",
        }
    )

    assert response.tools_used == []
    assert response.citations == []
    assert response.refused is False


def test_evaluate_case_record_contains_required_fields():
    case = EvalCase(
        id="case-1",
        question="如何重置 VPN 密码？",
        expected_route="support_agent",
        expected_tool="kb_search",
        must_have_citation=True,
        ground_truth_answer="重置 VPN 密码",
    )
    response = AgentResponse(
        answer="重置 VPN 密码",
        route="support_agent",
        tools_used=["kb_search"],
        citations=["kb/vpn.md"],
    )

    record = runner.evaluate_case(case, response)

    expected_fields = {
        "id",
        "question",
        "answer",
        "route",
        "tools_used",
        "citations",
        "refused",
        "route_pass",
        "route_score",
        "route_reason",
        "tool_pass",
        "tool_score",
        "tool_reason",
        "citation_pass",
        "citation_score",
        "citation_reason",
        "hallucination_pass",
        "hallucination_score",
        "hallucination_reason",
    }
    assert expected_fields.issubset(record.keys())
    assert record["route_pass"] is True
    assert record["tool_pass"] is True
    assert record["citation_pass"] is True
    assert record["hallucination_pass"] is True


def test_evaluate_case_records_route_failure_reason():
    case = EvalCase(id="case-1", question="Q", expected_route="ticket_agent")
    response = AgentResponse(answer="A", route="support_agent")

    record = runner.evaluate_case(case, response)

    assert record["route_pass"] is False
    assert "ticket_agent" in record["route_reason"]


def test_evaluate_case_records_hallucination_failure_reason():
    case = EvalCase(
        id="case-1",
        question="Q",
        expected_route="support_agent",
        should_refuse=True,
    )
    response = AgentResponse(answer="A", route="support_agent", refused=False)

    record = runner.evaluate_case(case, response)

    assert record["hallucination_pass"] is False
    assert "should_refuse" in record["hallucination_reason"]


def test_run_dataset_calls_client_and_writes_raw_jsonl(tmp_path, monkeypatch):
    dataset_path = tmp_path / "cases.jsonl"
    raw_output_path = tmp_path / "raw" / "latest.jsonl"
    dataset_path.write_text(
        "\n".join(
            [
                (
                    '{"id":"case-1","question":"如何重置 VPN 密码？",'
                    '"expected_route":"support_agent","must_have_citation":true,'
                    '"ground_truth_answer":"重置 VPN 密码"}'
                ),
                (
                    '{"id":"case-2","question":"请创建工单",'
                    '"expected_route":"ticket_agent","expected_tool":"create_ticket"}'
                ),
            ]
        ),
        encoding="utf-8",
    )
    calls = []

    def fake_post_chat(base_url, payload, session=None, timeout=(3.0, 30.0)):
        calls.append(
            {
                "base_url": base_url,
                "payload": payload,
                "session": session,
                "timeout": timeout,
            }
        )
        if payload["message"] == "请创建工单":
            return {
                "answer": "已创建工单",
                "route": "ticket_agent",
                "tools_used": ["create_ticket"],
                "citations": [],
            }
        return {
            "answer": "重置 VPN 密码",
            "route": "support_agent",
            "tools_used": [],
            "citations": ["kb/vpn.md"],
        }

    monkeypatch.setattr(runner, "post_chat", fake_post_chat)

    records = runner.run_dataset(
        str(dataset_path),
        "http://agent.local",
        session="dummy-session",
        timeout=(1.0, 2.0),
        raw_output_path=str(raw_output_path),
    )

    assert len(records) == 2
    assert [call["payload"] for call in calls] == [
        {"message": "如何重置 VPN 密码？"},
        {"message": "请创建工单"},
    ]
    assert all(call["base_url"] == "http://agent.local" for call in calls)
    assert all(call["session"] == "dummy-session" for call in calls)
    assert all(call["timeout"] == (1.0, 2.0) for call in calls)
    assert raw_output_path.exists()

    raw_lines = raw_output_path.read_text(encoding="utf-8").splitlines()
    raw_records = [json.loads(line) for line in raw_lines]
    assert len(raw_records) == 2
    assert raw_records[0]["case_id"] == "case-1"
    assert raw_records[0]["question"] == "如何重置 VPN 密码？"
    assert raw_records[0]["raw_response"]["route"] == "support_agent"
    assert raw_records[0]["detailed_record"]["citation_pass"] is True
    assert raw_records[1]["detailed_record"]["tool_pass"] is True
