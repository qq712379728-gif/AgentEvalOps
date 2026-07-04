from evalops.report import render_markdown, save_markdown_report


def test_render_markdown_contains_required_sections():
    overall = {
        "total_cases": 2,
        "route_accuracy": 1.0,
        "tool_success_rate": 1.0,
        "citation_accuracy": 0.5,
        "hallucination_rate": 0.5,
    }
    details = []

    markdown = render_markdown(overall, details)

    assert "# AgentEvalOps Evaluation Report" in markdown
    assert "## Summary" in markdown
    assert "## Metric details" in markdown
    assert "## Failed cases" in markdown
    assert "## Observations" in markdown
    assert "## Next actions" in markdown


def test_render_markdown_contains_summary_metrics():
    overall = {
        "total_cases": 2,
        "route_accuracy": 1.0,
        "tool_success_rate": 1.0,
        "citation_accuracy": 0.5,
        "hallucination_rate": 0.5,
    }

    markdown = render_markdown(overall, [])

    assert "Route accuracy" in markdown
    assert "Tool success rate" in markdown
    assert "Citation accuracy" in markdown
    assert "Hallucination rate" in markdown
    assert "0.50" in markdown


def test_render_markdown_contains_failed_cases_table():
    overall = {
        "total_cases": 1,
        "route_accuracy": 0.0,
        "tool_success_rate": 1.0,
        "citation_accuracy": 0.0,
        "hallucination_rate": 0.0,
    }
    details = [
        {
            "id": "Q001",
            "question": "How to reset VPN?",
            "route_pass": False,
            "tool_pass": True,
            "citation_pass": False,
            "hallucination_pass": True,
            "route_reason": "expected=support_agent, got=ticket_agent",
            "citation_reason": "missing citation",
        }
    ]

    markdown = render_markdown(overall, details)

    assert "| ID | Failed checks | Question | Reason |" in markdown
    assert "Q001" in markdown
    assert "route" in markdown
    assert "citation" in markdown


def test_save_markdown_report_writes_file(tmp_path):
    report_path = tmp_path / "nested" / "report.md"
    content = "# Report\n\nBody\n"

    save_markdown_report(str(report_path), content)

    assert report_path.exists()
    assert report_path.read_text(encoding="utf-8") == content
