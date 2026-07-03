from evalops.models import AgentResponse, EvalCase, EvalRunSummary
from evalops.report import write_markdown_report
from evalops.runner import run_eval


def test_run_eval_writes_markdown_report(tmp_path):
    report_path = tmp_path / "latest_report.md"

    summary = run_eval("evals/sample_eval.jsonl", report_path)

    assert summary.total_cases == 1
    assert summary.passed_cases == 1
    assert summary.report_path == str(report_path)
    assert report_path.exists()

    report_text = report_path.read_text(encoding="utf-8")
    assert "# AgentEvalOps Report" in report_text
    assert "total_cases: 1" in report_text
    assert "passed_cases: 1" in report_text
    assert "route_accuracy" in report_text
    assert "tool_success_rate" in report_text
    assert "hallucination_rate" in report_text
    assert "citation_accuracy" in report_text


def test_markdown_report_metrics_reflect_failed_response(tmp_path):
    report_path = tmp_path / "failed_report.md"
    summary = EvalRunSummary(total_cases=1, passed_cases=0, report_path=str(report_path))
    cases = [
        EvalCase(
            id="case-1",
            question="如何重置 VPN 密码？",
            expected_route="support_agent",
            expected_tools=["kb_lookup"],
            must_have_citation=True,
        )
    ]
    responses = [
        AgentResponse(
            answer="没有引用的错误路由回答",
            route="ticket_agent",
            tools_used=[],
            citations=[],
        )
    ]

    write_markdown_report(summary, report_path, cases=cases, responses=responses)

    report_text = report_path.read_text(encoding="utf-8")
    assert "- route_accuracy: 0.0" in report_text
    assert "- tool_success_rate: 0.0" in report_text
    assert "- citation_accuracy: 0.0" in report_text
