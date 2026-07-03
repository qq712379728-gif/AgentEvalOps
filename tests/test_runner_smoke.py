from pathlib import Path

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
