from evalops.runner import run_eval


def test_run_eval_writes_markdown_report(tmp_path):
    report_path = tmp_path / "latest_report.md"

    summary = run_eval("evals/sample_eval.jsonl", report_path)

    assert summary.total_cases == 1
    assert summary.passed_cases == 1
    assert summary.report_path == str(report_path)
    assert report_path.exists()

    report_text = report_path.read_text(encoding="utf-8")
    assert "# AgentEvalOps Evaluation Report" in report_text
    assert "## Summary" in report_text
    assert "## Metric details" in report_text
    assert "## Failed cases" in report_text
    assert "## Observations" in report_text
    assert "## Next actions" in report_text
    assert "| Total cases | 1 |" in report_text
    assert "| Route accuracy | 1.00 |" in report_text


def test_run_eval_report_reflects_failed_response(tmp_path, monkeypatch):
    report_path = tmp_path / "failed_report.md"

    class FailingClient:
        def ask(self, question):
            return {
                "answer": "没有引用的错误路由回答",
                "route": "ticket_agent",
                "tools_used": [],
                "citations": [],
            }

    monkeypatch.setattr("evalops.runner.LocalMockClient", FailingClient)

    run_eval("evals/sample_eval.jsonl", report_path)

    report_text = report_path.read_text(encoding="utf-8")
    assert "| Route accuracy | 0.00 |" in report_text
    assert "| Citation accuracy | 0.00 |" in report_text
    assert "| ID | Failed checks | Question | Reason |" in report_text
